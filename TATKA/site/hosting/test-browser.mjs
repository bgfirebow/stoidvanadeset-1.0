// A customer's whole visit in a real browser: register, send an inquiry, cancel it, forget the password. Run by .github/workflows/test-hosting.yml
import { chromium } from 'playwright-core';
import fs from 'node:fs';
const S = 'http://localhost:8000/stoidvanadeset/', MAIL = process.argv[2] + '/letter', P = 'Парола-1234', N = 'Нова+Парола9';
const b = await chromium.launch({ channel: 'chrome' }), page = await b.newPage({ locale: 'bg-BG' });
page.setDefaultTimeout(8000);
const errors = []; page.on('pageerror', e => errors.push(e.message));
const ok = (what, yes) => { console.log(`${yes ? 'ok   ' : 'WRONG'} ${what}`); if (!yes) process.exitCode = 1; };
const letter = async () => {
  for (let i = 0; i < 50 && !fs.existsSync(MAIL); i++) await new Promise(r => setTimeout(r, 100));
  const m = fs.readFileSync(MAIL, 'utf8'); fs.rmSync(MAIL); return Buffer.from(/base64\n\n([\s\S]*?)\n--/.exec(m)[1], 'base64').toString();
};
try {
  await page.goto(S);
  await page.click('.acct > button'); await page.click('.acct a[href*="view=register"]');
  await page.fill('[name=name]', 'Иван Тестов'); await page.fill('[name=email]', 'ivan@example.com'); await page.fill('[name=phone]', '0888 000 000');
  await page.fill('[name=password]', P); await page.fill('[name=password2]', P); await page.check('[name=agree]');
  await page.click('form button.accent'); await page.waitForURL(S);
  ok('registered and back on the home page', (await page.innerText('.acct > button')).includes('Иван'));
  await page.click('.acct > button'); await page.click('.acct a[href="account.html#details"]');
  await page.fill('[name=address]', 'София, ул. Пробна 1'); await page.click('.content form button.accent'); await page.waitForSelector('.ok:has-text("запазени")');
  ok('address saved', true);
  await page.goto(S + 'catalog.html?cat=wine-racks'); await page.click('.grid .ph'); await page.click('.modal .ask');
  await page.waitForSelector('form.inq');
  ok('the form is filled in from the account', await page.inputValue('[name=fullname]') === 'Иван Тестов' && await page.inputValue('form.inq [name=address]') === 'София, ул. Пробна 1');
  await page.check('[name=consent]'); await page.click('form.inq button[type=submit]'); await page.waitForSelector('.modal .done');
  const id = /W\d{6}-[0-9A-F]{4}/.exec(await page.innerText('.modal'))?.[0]; ok(`inquiry sent (${id})`, !!id);
  ok('the shop gets a letter', (await letter()).includes(id));
  await page.goto(S + 'account.html#orders'); const row = page.locator(`tr[data-id="${id}"]`); await row.waitFor();
  ok('it is in the account', (await row.innerText()).includes('Получено'));
  await row.locator('.ask').click(); await page.click('tr.confirm .yes'); await page.waitForSelector('.ok:has-text("отказано")');
  ok('cancelled', (await row.innerText()).includes('Отказано')); await letter();
  await page.click('.side-menu .out'); await page.waitForSelector('.to-forgot');
  ok('signed out', page.url() === S + 'account.html?view=login');
  await page.fill('[name=email]', 'ivan@example.com'); await page.fill('[name=password]', 'грешна'); await page.click('form button.accent'); await page.waitForSelector('.err:has-text("Грешен")');
  ok('wrong password is refused', true);
  await page.click('.to-forgot'); await page.fill('[name=email]', 'ivan@example.com'); await page.click('form button.accent'); await page.waitForSelector('.ok:has-text("изпратихме")');
  const token = /reset=([0-9a-f]{64})/.exec(await letter())[1];
  await page.goto(S + 'account.html?reset=' + token); await page.fill('[name=password]', N); await page.fill('[name=password2]', N); await page.click('form button.accent');
  await page.waitForSelector('.side-menu'); ok('new password from the letter', page.url() === S + 'account.html');
  await page.click('.side-menu .out'); await page.waitForSelector('.to-forgot');
  for (const bad of ['/\\example.com', '//example.com', 'https://example.com/', 'javascript:alert(1)']) {
    await page.goto(S + 'account.html?view=login&next=' + encodeURIComponent(bad));
    await page.fill('[name=email]', 'ivan@example.com'); await page.fill('[name=password]', N); await page.click('form button.accent'); await page.waitForSelector('.side-menu');
    ok(`is not sent to ${bad}`, page.url() === S + 'account.html');
    await page.click('.side-menu .out'); await page.waitForSelector('.to-forgot');
  }
  ok('no errors on the pages ' + errors.join('; '), !errors.length);
} catch (e) { console.log('WRONG', page.url(), e.message); console.log((await page.innerText('body').catch(() => '')).slice(0, 800)); process.exitCode = 1; }
await b.close();
