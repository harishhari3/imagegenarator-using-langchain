const form = document.getElementById('gen-form');
const promptEl = document.getElementById('prompt');
const sizeEl = document.getElementById('size');
const qualityEl = document.getElementById('quality');
const refineEl = document.getElementById('refine');
const statusEl = document.getElementById('status');
const resultEl = document.getElementById('result');
const usedPromptEl = document.getElementById('used-prompt');
const imgEl = document.getElementById('image');
const downloadEl = document.getElementById('download');

function setLoading(isLoading, message = '') {
  const btn = document.getElementById('generate');
  btn.disabled = isLoading;
  statusEl.textContent = message;
  statusEl.classList.toggle('hidden', !message);
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const prompt = promptEl.value.trim();
  if (!prompt) return;

  setLoading(true, 'Generating... This may take a few seconds.');
  resultEl.classList.add('hidden');
  imgEl.removeAttribute('src');
  downloadEl.removeAttribute('href');

  try {
    const res = await fetch('/api/generate-image', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        prompt,
        size: sizeEl.value,
        quality: qualityEl.value,
        refine_prompt: refineEl.checked,
      }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error (${res.status})`);
    }

    const data = await res.json();
    const b64 = data.image_b64;
    const usedPrompt = data.used_prompt;

    const dataUrl = `data:image/png;base64,${b64}`;
    imgEl.src = dataUrl;
    usedPromptEl.textContent = usedPrompt;
    downloadEl.href = dataUrl;
    resultEl.classList.remove('hidden');
    setLoading(false, '');
  } catch (err) {
    console.error(err);
    setLoading(false, String(err.message || err));
  }
});


