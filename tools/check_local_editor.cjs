// Run with Node.js after building the editor and starting a loopback server.
const { chromium } = require('../local_editor_source/node_modules/@playwright/test')
const assert = require('node:assert/strict')

async function check() {
  const port = Number(process.argv[2] || 8188)
  const base = 'http://127.0.0.1:' + port
  const browser = await chromium.launch({
    channel: 'chrome', headless: true, args: ['--disable-background-networking']
  })
  try {
    const page = await browser.newPage({ serviceWorkers: 'block' })
    const errors = []
    await page.route('**/*', route => {
      const url = new URL(route.request().url())
      if (url.origin === base || ['data:', 'blob:'].includes(url.protocol)) return route.continue()
      errors.push(url.origin)
      return route.abort()
    })
    await page.routeWebSocket('**/*', socket => {
      if (new URL(socket.url()).origin === base.replace('http:', 'ws:')) socket.connectToServer()
      else {
        errors.push('external WebSocket')
        socket.close()
      }
    })
    await page.exposeFunction('reportPolicyViolation', directive => errors.push(directive))
    await page.addInitScript(() => {
      document.addEventListener('securitypolicyviolation', event =>
        window.reportPolicyViolation(event.effectiveDirective))
    })
    page.on('pageerror', error => errors.push(error.message))
    const response = await page.goto(base)
    assert.match(response.headers()['content-security-policy'], /connect-src 'self'/)
    await page.waitForFunction(() => window.app?.graph && !!window.app?.canvas)
    await page.waitForTimeout(3000)
    assert.deepEqual(errors, [])
    console.log('Editor opened without external requests, CSP violations or page errors.')
  } finally {
    await browser.close()
  }
}

check().catch(error => {
  console.error(error)
  process.exitCode = 1
})
