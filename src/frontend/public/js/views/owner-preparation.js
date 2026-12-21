import {button, icon} from './owner-ui.js';

// Old servers have no preparation flags. Never infer an in-progress job from missing data.
export function preparationNotice(recs, state = '') {
  const preview = recs.preview === true;
  let message, action = '';
  if (state === 'ready') {
    message = 'Đã có kết quả mới. Bạn có thể xem khi đã đối chiếu xong.';
    action = button('Xem kết quả', 'reload');
  } else if (state === 'paused') {
    message = 'Chưa xác nhận được kết quả mới. Bạn vẫn có thể xem số liệu bên dưới.';
    action = button('Kiểm tra lại', 'reload');
  } else if (recs.preparing) {
    message = preview
      ? 'Đang phân tích các kênh. Bạn có thể xem số liệu trước và lưu chiến lược khi có kết quả.'
      : 'Đang cập nhật phân tích. Bạn vẫn có thể xem kết quả hiện tại.';
  } else if (recs.retryable) {
    message = preview ? 'Phân tích chưa hoàn tất. Bản xem trước chỉ dùng để đối chiếu.'
      : 'Một số kênh chưa có kết quả phân tích. Bạn vẫn có thể xem số liệu đã đối chiếu.';
    action = button('Thử phân tích lại', 'retry-prevention');
  } else if (preview) {
    message = 'Chưa có kết quả để lưu chiến lược.';
    action = button('Kiểm tra lại', 'reload');
  } else return '';
  return `<div class="ow-feedback oc-preparation" data-preparation>
    ${icon(state === 'ready' ? 'check' : recs.preparing && !state ? 'clock' : 'info')}
    <div role="status">${preview ? '<strong>Xem trước số liệu</strong> ' : ''}${message}</div>
    ${action}</div>`;
}

export function validateScope(mid, release, data) {
  if ((data.merchant_id && data.merchant_id !== mid) || (release && data.release_id !== release))
    throw Object.assign(new Error('stale_version'), {status:409});
}

export async function readPrevention(api, mid, prior, signal, retry) {
  // Only observations are immutable for a release. Recipients, tasks and permissions are live.
  const previous = prior?.mid === mid && prior.metrics?.release_id ? prior.metrics : null;
  const [recs, fresh] = await Promise.all([
    api.recommendations(mid, {signal, retry}),
    previous ? null : api.channels(mid, signal),
  ]);
  signal.throwIfAborted();
  validateScope(mid, null, recs);
  const metrics = fresh ?? (previous.release_id === recs.release_id ? previous : await api.channels(mid, signal));
  validateScope(mid, null, metrics);
  validateScope(mid, metrics.release_id, recs);
  return {mid, metrics, recs};
}

// Poll one cheap status read at a time. The full projection is fetched once on completion.
export function watchPreparation(api, mid, release, signal, onReady, onError) {
  let timer, attempts = 0, failures = 0;
  function schedule() {
    if (signal.aborted) return;
    timer = setTimeout(check, Math.min(6000, 1500 * (1 + attempts)));
  }
  async function check() {
    if (signal.aborted) return;
    if (globalThis.document?.hidden) return schedule();
    try {
      attempts++;
      const status = await api.recommendationStatus(mid, signal);
      if (signal.aborted) return;
      validateScope(mid, release, status);
      if (!status.preparing) {
        const recs = await api.recommendations(mid, {signal});
        if (signal.aborted) return;
        validateScope(mid, release, recs);
        // Another run may have started between these two reads.
        if (!recs.preparing) return onReady(recs);
      }
      failures = 0;
    } catch (error) {
      if (signal.aborted) return;
      if ([401,403,404,409].includes(error.status) || ++failures >= 3) return onError(error);
    }
    if (attempts >= 32) return onError(new Error('pending'));
    schedule();
  }
  signal.addEventListener('abort', () => clearTimeout(timer), {once:true});
  schedule();
}
