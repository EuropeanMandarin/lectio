// Tag oder Nacht vor dem ersten Zeichnen setzen: eigene Wahl, sonst Einstellung des Geräts
(() => {
  const m = matchMedia('(prefers-color-scheme:dark)');
  const lies = () => { try { return localStorage.getItem('lectio-thema'); } catch { return null; } };
  const setze = () => {
    const w = lies(), n = w ? w === 'nacht' : m.matches;
    document.documentElement.dataset.thema = n ? 'nacht' : 'tag';
    document.querySelector('meta[name=theme-color]').content = n ? '#1d1312' : '#f7f3e9';
    const k = document.getElementById('thema'); if (k) k.textContent = n ? 'Tag' : 'Nacht';
    dispatchEvent(new Event('thema'));
  };
  m.addEventListener('change', setze); setze();
  addEventListener('DOMContentLoaded', () => {
    setze();
    document.getElementById('thema').onclick = () => {
      const neu = document.documentElement.dataset.thema === 'nacht' ? 'tag' : 'nacht';
      try { neu === (m.matches ? 'nacht' : 'tag') ? localStorage.removeItem('lectio-thema') : localStorage.setItem('lectio-thema', neu); } catch { }
      setze(); if (!lies() && neu !== (m.matches ? 'nacht' : 'tag')) document.documentElement.dataset.thema = neu;
    };
  });
})();
