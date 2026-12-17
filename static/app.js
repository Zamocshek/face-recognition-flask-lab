function connectForm(formId, previewId, outputId, isRecognition) {
  const form = document.getElementById(formId);
  const preview = document.getElementById(previewId);
  const output = document.getElementById(outputId);
  const input = form.elements.image;
  const button = form.querySelector('button');
  let previewUrl = null;

  input.addEventListener('change', () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    const file = input.files[0];
    previewUrl = file ? URL.createObjectURL(file) : null;
    preview.hidden = !previewUrl;
    if (previewUrl) preview.src = previewUrl;
  });

  function show(message, state) {
    output.replaceChildren(document.createTextNode(message));
    output.dataset.state = state;
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    button.disabled = true;
    show('Обробляємо зображення…', '');
    try {
      const response = await fetch(form.action, {method: 'POST', body: new FormData(form)});
      const result = await response.json();
      if (!response.ok) {
        show(result.message || 'Не вдалося обробити фото.', 'danger');
        return;
      }
      show(result.message, result.category);
      if (isRecognition && result.name) {
        const score = Math.max(0, Math.min(100, result.confidence));
        show(`${result.name} · оцінка FaceDB ${score.toFixed(0)} %`, 'success');
        const meter = document.createElement('progress');
        meter.max = 100;
        meter.value = score;
        meter.setAttribute('aria-label', 'Оцінка схожості FaceDB');
        output.append(meter);
      } else if (!isRecognition) {
        document.getElementById('sample-count').textContent = String(result.count);
      }
    } catch {
      show('Не вдалося отримати відповідь від сервера.', 'danger');
    } finally {
      button.disabled = false;
    }
  });
}

connectForm('addFaceForm', 'addPhoto', 'addResult', false);
connectForm('recognizeFaceForm', 'recognizePhoto', 'recognitionResult', true);
