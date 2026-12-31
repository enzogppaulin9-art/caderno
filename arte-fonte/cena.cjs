// node cena.cjs [tarde|manha] [pe|deitada]: desenha a cena e guarda em PNG
const { chromium } = require('playwright')
;(async () => {
  const b = await chromium.launch(), p = await b.newPage(), q = process.argv.slice(2)
  p.on('pageerror', e => console.log('ERRO', e.message)); await p.goto('file://' + __dirname + '/cena.html')
  for (const nome of q[0] ? [q[0]] : ['tarde', 'manha']) for (const d of q[1] ? [q[1]] : ['pe', 'deitada']) {
    const u = await p.evaluate(([n, d]) => { pinta(d ? 2000 : 1080, d ? 1300 : 1920, n, d); return document.getElementById('c').toDataURL('image/png') }, [nome, d === 'deitada'])
    require('fs').writeFileSync(`${__dirname}/${nome}-${d}.png`, Buffer.from(u.split(',')[1], 'base64'))
  }
  await b.close()
})()
