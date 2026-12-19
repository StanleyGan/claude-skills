import { createServer } from 'node:http'
import { config } from './config.ts'

const server = createServer((req, res) => {
  if (req.url === '/healthz') {
    res
      .writeHead(200, { 'content-type': 'application/json' })
      .end('{"status":"ok"}')
    return
  }
  res.writeHead(404).end()
})

server.listen(config.port, () => {
  console.log(
    JSON.stringify({ level: 'info', msg: 'listening', port: config.port }),
  )
})
