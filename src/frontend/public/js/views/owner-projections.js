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
