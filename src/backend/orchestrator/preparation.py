"""Share live C07 work between startup, a changed goal, and owner views."""
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from threading import Lock
from time import monotonic

from backend.common.canonical import digest
from backend.governance.output_guard import guard_version
from backend.prevention.owner import _context_entry
from backend.shared_state.errors import VersionConflict

_WORKERS = ThreadPoolExecutor(max_workers=2, thread_name_prefix='finora-prevention')


class Preparation:
    def __init__(self, workflow):
        self.workflow = workflow
        self._lock = Lock()
        self._jobs = {}
        self._failed = {}

    def snapshot(self, release):
        mid = release.merchant_id
        state = _context_entry(self.workflow.store, mid)
        context = state['payload'] if state else {}
        # Even a change from A to B and back to A invalidates the first writer.
        revision = (state['kind'], state['version']) if state else None
        return (mid, release.release_id, digest(context), revision, guard_version()), context

    def key(self, release):
        return self.snapshot(release)[0]

    def status(self, key):
        with self._lock:
            job = self._jobs.get(key)
            return bool(job and not job.done()), key in self._failed

    def start(self, ctx, release, *, key=None, retry=False):
        key = key or self.key(release)
        with self._lock:
            current = self._jobs.get(key)
            if current and not current.done():
                return current
            self._failed.pop(key, None)
            job = _WORKERS.submit(copy_context().run, self._run, ctx, release, key, retry)
            self._jobs[key] = job

        def finished(future):
            with self._lock:
                if self._jobs.get(key) is future:
                    del self._jobs[key]
                    if future.cancelled() or future.exception() is not None:
                        self._failed[key] = monotonic()
                        if len(self._failed) > 128:
                            self._failed.pop(next(iter(self._failed)))
        job.add_done_callback(finished)
        return job

    def _run(self, ctx, release, key, retry):
        self.workflow.store.require_active_release(release.merchant_id, release.release_id)
        if key != self.key(release):
            raise VersionConflict('recommendation inputs changed in queue')
        return self.workflow.recommend(ctx, release, retry=retry, generation=key)
