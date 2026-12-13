(function (Finora) {
  'use strict';
  const ids = { owner: 'ACC-LEHA', accountant: 'ACC-MAI', accountant2: 'ACC-KHOA' };
  const params = new URLSearchParams(location.search);
  const explicit = params.get('mock') === '1';
  let selected = params.get('principal');
  try {
    selected ||= sessionStorage.getItem('finora.principal');
  } catch {}
  if (!Object.values(ids).includes(selected))
    selected = ['#workspace', '#knowledge'].includes(location.hash) ? ids.accountant : ids.owner;
  const identity = {
    get id() {
      return selected;
    },
    get roleKey() {
      return Object.keys(ids).find((key) => ids[key] === selected);
    },
    select(key) {
      if (!ids[key]) return;
      selected = ids[key];
      try {
        sessionStorage.setItem('finora.principal', selected);
      } catch {}
    },
    ids,
  };
  function request(path, payload) {
    return Finora.api.request(path, payload === undefined ? {} : { method: 'POST', payload });
  }
  Finora.identity = identity;
  Finora.accountantApi = { request, explicit, isMock: () => explicit };
})(window.Finora);
