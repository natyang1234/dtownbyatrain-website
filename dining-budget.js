// Enhance the printed examples without collecting booking details.
(() => {
  const panel = document.querySelector('#dining-budget');
  if (!panel) return;
  function openFromLink() {
    if (location.hash === '#dining-budget') panel.open = true;
  }
  window.addEventListener('hashchange', openFromLink);
  document.querySelectorAll('a[href="#dining-budget"]').forEach(link => {
    link.addEventListener('click', () => { panel.open = true; });
  });
  openFromLink();
  const english = document.documentElement.lang === 'en';
  const money = n => 'NT$' + n.toLocaleString('en-US');
  const controls = document.createElement('div');
  controls.className = 'budget-controls';
  function picker(title, values, initial, format) {
    const label = document.createElement('label');
    label.textContent = title;
    const select = document.createElement('select');
    for (const n of values) select.add(new Option(format(n), String(n), false, n === initial));
    label.append(select);
    controls.append(label);
    return select;
  }
  const party = picker(english ? 'Guests' : '用餐人數', Array.from({length: 13}, (_, i) => i + 2), 4, String);
  const spend = picker(english ? 'Per guest before service' : '每人餐飲預算（未含服務費）',
    [600, 800, 1000, 1200, 1500], 600, money);
  const total = document.createElement('output');
  total.setAttribute('aria-live', 'polite');
  total.setAttribute('aria-atomic', 'true');
  function update() {
    const subtotal = Number(party.value) * Number(spend.value);
    const fee = subtotal / 10;
    total.textContent = english
      ? money(subtotal) + ' + ' + money(fee) + ' service = ' + money(subtotal + fee) + ' total'
      : '餐飲 ' + money(subtotal) + ' ＋ 服務費 ' + money(fee) + ' ＝ 全桌 ' + money(subtotal + fee);
  }
  controls.addEventListener('change', update);
  update();
  panel.querySelector('summary').after(controls, total);
})();
