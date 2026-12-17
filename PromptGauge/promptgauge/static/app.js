const $ = (id) => document.getElementById(id);
let dataset;
let lastResults;
const defaultPrompt = 'You are a helpful support assistant. Summarize the next action clearly. Return only the result.';
const baselinePrompt = 'You are a helpful assistant. Reply briefly to the customer.';

async function loadDataset() {
  const response = await fetch('/api/dataset');
  dataset = await response.json();
  $('prompt').value = defaultPrompt;
  $('baseline').value = baselinePrompt;
  $('datasetDescription').textContent = dataset.description;
  $('caseCount').textContent = `${dataset.cases.length} CASES`;
  $('cases').innerHTML = dataset.cases.map((item) => `<article class="case"><div class="case-top">${escapeHtml(item.name)}<span>${escapeHtml(item.id)}</span></div><p>${escapeHtml(item.input)}</p><details><summary>Expected & checks</summary><div>Expected: ${escapeHtml(item.expected || '—')}<br>Checks: ${escapeHtml(JSON.stringify(item.checks))}</div></details></article>`).join('');
}

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}

function render(report, baseline) {
  lastResults = report;
  $('passRate').textContent = `${Math.round(report.pass_rate * 100)}%`;
  $('passCount').textContent = `${report.passed} of ${report.total} cases passed`;
  $('latency').textContent = report.avg_latency_ms == null ? '—' : `${report.avg_latency_ms} ms`;
  const before = new Map(baseline.results.map((row) => [row.id, row.metrics.passed]));
  const regressions = report.results.filter((row) => before.get(row.id) && !row.metrics.passed).length;
  $('regressions').textContent = regressions;
  $('summary').textContent = `${Math.round(baseline.pass_rate * 100)}% baseline → ${Math.round(report.pass_rate * 100)}% candidate. ${regressions ? `${regressions} regression${regressions === 1 ? '' : 's'} detected.` : 'No regressions against the baseline.'}`;
  $('resultList').innerHTML = report.results.map((row) => {
    const m = row.metrics;
    const checks = [['Pass',m.passed],['Exact match',m.exact_match],['Required phrases',m.contains],['Valid JSON',m.valid_json]]
      .filter(([,value]) => value !== null && value !== undefined)
      .map(([name,ok]) => `<span class="assertion ${ok ? '' : 'fail'}">${ok ? '✓' : '×'} ${name}</span>`).join('');
    const regressed = before.get(row.id) && !m.passed;
    return `<article class="result-card ${m.passed ? 'pass' : 'fail'}"><div class="result-title">${escapeHtml(row.name)}<span class="badge">${regressed ? 'REGRESSION' : row.error ? 'ERROR' : m.passed ? 'PASS' : 'REVIEW'} ${row.latency_ms == null ? '' : `· ${row.latency_ms} ms`}</span></div><p><b>Input</b> · ${escapeHtml(row.input)}</p>${row.error ? `<pre>${escapeHtml(row.error)}</pre>` : `<pre>${escapeHtml(row.output)}</pre>`}<div class="assertions">${checks}</div></article>`;
  }).join('');
}

async function run() {
  const button = $('run');
  button.disabled = true;
  $('runState').textContent = 'RUNNING';
  $('runState').classList.add('running');
  $('summary').textContent = 'Running baseline, then candidate…';
  try {
    const evaluatePrompt = async (prompt) => {
      const response = await fetch('/api/evaluate', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt,cases:dataset.cases,provider:$('provider').value,base_url:$('baseUrl').value,model:$('model').value})});
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Evaluation failed');
      return result;
    };
    const baseline = await evaluatePrompt($('baseline').value);
    const candidate = await evaluatePrompt($('prompt').value);
    render(candidate, baseline);
    $('runState').textContent = 'COMPLETE';
  } catch (error) {
    $('summary').textContent = error.message;
    $('runState').textContent = 'ERROR';
  } finally {
    button.disabled = false;
    $('runState').classList.remove('running');
  }
}

$('run').addEventListener('click', run);
$('reset').addEventListener('click', () => { $('prompt').value = defaultPrompt; $('baseline').value = baselinePrompt; $('resultList').replaceChildren(); $('passRate').textContent = '—'; $('passCount').textContent='Compare prompts on the dataset'; $('latency').textContent='—'; $('regressions').textContent='—'; $('runState').textContent='READY'; $('summary').textContent='Compare a candidate with the baseline to inspect outputs and regressions.'; });
$('provider').addEventListener('change', (event) => { const custom = event.target.value === 'openai-compatible'; $('baseUrl').hidden = !custom; $('model').hidden = !custom; $('providerLabel').textContent = custom ? 'OpenAI-compatible API' : 'Built-in simulator'; });
document.addEventListener('keydown', (event) => { if ((event.metaKey || event.ctrlKey) && event.key === 'Enter') run(); });
loadDataset().catch((error) => { $('summary').textContent = `Could not load dataset: ${error.message}`; });
