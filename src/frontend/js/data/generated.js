(function (Finora) {
'use strict';

const source = () => window.FINORA_DATA;

function merchantView(merchantId) {
  const data = source();
  const merchant = data?.merchants.find(entry => entry.id === merchantId);
  if (!merchant) return null;
  const findings = data.findings.filter(entry => entry.merchant_id === merchantId);
  return {
    merchant,
    findings,
    counts: {
      orders: merchant.kpi.orders,
      findings: findings.length,
      exceptions: findings.filter(entry => entry.is_exception).length,
      inTransit: findings.filter(entry => entry.code === 'IN_TRANSIT').length,
    },
  };
}

const kpiShape = {
  orders: 'integer', gmv: 'integer', payable: 'integer', fees: 'integer', received: 'integer',
  fee_rate_bps: 'integer', exposure_short: 'integer', exposure_excess: 'integer', in_transit: 'integer',
  exceptions: 'integer', in_transit_count: 'integer', cycle_days: 'number', digital_share: 'number',
  cod_share: 'number', cash_share: 'number', marketplace_share: 'number', repeat_share: 'number', days: 'integer',
};
const merchantShape = {
  id: 'string', name: 'string', legal_name: 'string', type: 'string', size: 'string',
  industry: 'string', industry_code: 'string', city: 'string', channels: ['string'], vat: 'boolean',
  kpi: kpiShape, monthly: ['object'], daily: ['object'], providers: ['object'], cod: ['object'],
  contracts: 'object', status_money: { received: 'integer', exception: 'integer', in_transit: 'integer' },
  recent: ['object'],
};
const findingShape = {
  id: 'string', order_id: 'string', merchant_id: 'string', channel: 'string', code: 'string', name: 'string',
  definition: 'string', action: 'string', owner: 'string or null', stage: 'string', difficulty: 'string',
  is_exception: 'boolean', exposure: 'integer', approvers: 'integer', evidence: ['string'],
  why: 'string', order_time: 'string', rule: 'string',
};
const shape = {
  generated_from: 'string', cutoff: 'string', months: ['string'], merchants: [merchantShape], findings: [findingShape],
  benchmarks: 'object', carriers: 'object', root_causes: 'object', tickets_open: 'integer',
};

const isRecord = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const matches = (value, type) => {
  if (type === 'object') return isRecord(value);
  if (type === 'integer') return Number.isSafeInteger(value);
  if (type === 'number') return Number.isFinite(value);
  if (type === 'string or null') return value === null || typeof value === 'string';
  return typeof value === type;
};

function validateContract(data = source()) {
  const issues = [];
  function check(value, spec, path) {
    if (Array.isArray(spec)) {
      if (!Array.isArray(value)) issues.push(`${path}: expected array`);
      else value.forEach((entry, index) => check(entry, spec[0], `${path}[${index}]`));
    } else if (typeof spec === 'object') {
      if (!isRecord(value)) issues.push(`${path}: expected object`);
      else for (const [field, fieldSpec] of Object.entries(spec)) {
        const fieldPath = `${path}.${field}`;
        if (!Object.hasOwn(value, field)) issues.push(`${fieldPath}: missing required field`);
        else check(value[field], fieldSpec, fieldPath);
      }
    } else if (!matches(value, spec)) {
      issues.push(`${path}: expected ${spec}`);
    }
  }
  check(data, shape, 'FINORA_DATA');
  return issues;
}

Finora.data.generated = { merchantView, validateContract };
})(window.Finora);
