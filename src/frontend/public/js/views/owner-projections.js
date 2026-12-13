const names = { POS: 'Tại quầy', WEB: 'Website', MARKETPLACE: 'Sàn thương mại', SOCIAL: 'Mạng xã hội' };

export function projectMetrics(data) {
  if (Array.isArray(data.channels)) return data;
  const groups = new Map();
  for (const { channel, metrics } of data.segments) {
    const group = groups.get(channel) || {
      channel,
      label: names[channel] || channel,
      sales_vnd: 0,
      received_vnd: 0,
      fee_vnd: 0,
      fee_base_vnd: 0,
      fee_samples: 0,
    };
    const fee = metrics.effective_fee_bps;
    for (const [key, value] of Object.entries({
      sales_vnd: metrics.sales_revenue_vnd.value,
      received_vnd: metrics.receipts_vnd.value,
      fee_vnd: fee.numerator,
      fee_base_vnd: fee.denominator,
      fee_samples: fee.sample_size,
    })) {
      group[key] = Number.isFinite(group[key]) && Number.isFinite(value) ? group[key] + value : null;
    }
    group.fee_bps =
      group.fee_base_vnd && group.fee_vnd !== null
        ? Math.round((10000 * group.fee_vnd) / group.fee_base_vnd)
        : null;
    groups.set(channel, group);
  }
  return {
    merchant_id: data.merchant_id,
    start: data.window.start,
    end: data.window.end,
    channels: [...groups.values()],
  };
}

export function projectRecommendations(data) {
  if (Array.isArray(data.items)) return data;
  return {
    version: null,
    items: data.recommendations.map((item) => {
      const alt = item.vpbank_alternative;
      return {
        ...item,
        condition: item.conditions.join(' '),
        vpbank: alt && {
          ...alt,
          when_better: alt.when_better.join(' '),
          sources: alt.sources.map((src) =>
            typeof src === 'string' ? src : `${src.path} (${src.observed_on})`,
          ),
        },
        questions: [],
        options: [],
        selected: null,
      };
    }),
  };
}
