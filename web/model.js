// Recreate scikit-learn's TF-IDF normalisation and linear class scores.
function classify(text, model = sample) {
  const features = new Map();
  let matches = 0;
  function add(token) {
    if (!Object.hasOwn(model.vocab, token)) return;
    const index = model.vocab[token];
    features.set(index, (features.get(index) || 0) + 1);
    matches++;
  }
  if (model.chars) {
    for (const word of text.toLowerCase().split(/\s+/).filter(Boolean)) {
      const padded = ' ' + word + ' ';
      for (let n = 3; n <= 5; n++) {
        for (let j = 0; j <= Math.max(0, padded.length - n); j++) add(padded.slice(j, j + n));
        if (n >= padded.length) break;
      }
    }
  } else {
    for (const word of text.toLowerCase().match(/[\p{L}\p{N}_]{2,}/gu) || []) add(word);
  }
  if (!matches) return {label:'Unknown', matches:0};
  let norm = 0;
  for (const [i, count] of features) {
    const value = count * model.idf[i];
    norm += value ** 2;
    features.set(i, value);
  }
  const scores = [...model.bias];
  for (const [i, value] of features) {
    scores.forEach((s, j) => { scores[j] = s + model.weights[j][i] * value / Math.sqrt(norm); });
  }
  return {label:model.labels[scores.indexOf(Math.max(...scores))], matches:features.size};
}
