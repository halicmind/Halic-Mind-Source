// Separate from the application so a failed module download can still be retried.
(() => {
  const boot = document.querySelector('#app .boot');
  if (!boot) return;
  const form = boot.querySelector('form');
  form.addEventListener('submit', event => {
    event.preventDefault();
    location.reload();
  });
  function report(message, stop) {
    if (!boot.isConnected) return;
    boot.querySelector('p').textContent = message;
    form.hidden = false;
    if (stop) boot.querySelector('.loader')?.remove();
  }
  const slow = setTimeout(() => report('Bağlantı bekleniyor. Biraz daha bekleyebilir veya yeniden deneyebilirsin.', false), 6000);
  const late = setTimeout(() => report('Öğrenci alanının açılması beklenenden uzun sürdü.', true), 20000);
  document.querySelector('script[type="module"]').addEventListener('error', () => {
    clearTimeout(slow);
    clearTimeout(late);
    report('Uygulama yüklenemedi. Bağlantını kontrol edip yeniden dene.', true);
  });
})();
