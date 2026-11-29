// Run explicitly against a disposable, seeded KEVILO database behind local TLS.
import assert from 'node:assert/strict';
import { chromium, expect } from '@playwright/test';

const url = new URL(process.argv[2]);
assert(url.protocol === 'https:' && ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname),
  'Cần URL HTTPS loopback của lab.');
assert(!url.username && !url.password && url.pathname === '/' && !url.search && !url.hash,
  'Chỉ truyền origin của lab.');
const origin = url.origin;
const address = '123 Đường Demo';
const phone = '0000000000';
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE_PATH });

try {
  const page = await browser.newPage({ serviceWorkers: 'block' });
  const rejected = [];
  const mixedContent = [];
  let requests = 0;
  await page.route('**/*', async route => {
    const target = new URL(route.request().url());
    if (['data:', 'blob:'].includes(target.protocol)) return route.continue();
    if (target.origin !== origin) {
      rejected.push(target.protocol);
      return route.abort();
    }
    requests++;
    return route.continue();
  });
  page.on('console', message => {
    if (/mixed content/i.test(message.text())) mixedContent.push(message.type());
  });

  const catalog = await page.goto(origin + '/products');
  assert.equal(catalog?.status(), 200);
  const tls = await catalog.securityDetails();
  assert(tls && ['TLS 1.2', 'TLS 1.3'].includes(tls.protocol));
  await page.locator('a[href="/products/10000000-0000-4000-8000-000000000001"]').first().click();
  await page.getByRole('button', { name: 'Thêm vào giỏ hàng' }).click();
  await page.goto(origin + '/cart');
  await page.getByLabel('Họ và tên người nhận').fill('Khách Demo');
  await page.getByLabel('Email liên hệ').fill('a02@example.invalid');
  await page.getByLabel('Số điện thoại người nhận').fill(phone);
  await page.getByLabel('Địa chỉ giao hàng').fill(address);
  const [response] = await Promise.all([
    page.waitForResponse(res => res.url() === origin + '/api/orders' && res.request().method() === 'POST'),
    page.getByRole('button', { name: 'Xác nhận đặt hàng' }).click(),
  ]);
  assert.equal(response.status(), 201);
  assert.equal(response.request().redirectedFrom(), null);
  const { data } = await response.json();
  assert.equal(data.shippingAddress, address);
  assert.equal(data.customerPhone, phone);
  await expect(page.getByRole('heading', { name: 'Đặt hàng thành công!' })).toBeVisible();
  await expect(page.getByText(address, { exact: true })).toBeVisible();
  assert.deepEqual(rejected, [], 'Có yêu cầu khác origin HTTPS của lab.');
  assert.deepEqual(mixedContent, [], 'Trình duyệt phát hiện nội dung trộn HTTP/HTTPS.');
  console.log(`${tls.protocol}; ${requests} yêu cầu HTTPS cùng origin; POST /api/orders 201.`);
  console.log('API trả đúng địa chỉ và số điện thoại giả; trang xác nhận hiển thị đúng địa chỉ.');
} finally {
  await browser.close();
}
