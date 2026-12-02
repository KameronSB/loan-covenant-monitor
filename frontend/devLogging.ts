import { randomUUID } from 'node:crypto'
import type { Plugin } from 'vite'

export function developmentLogs(): Plugin {
  return {
    name: 'lcm-development-logs',
    apply: 'serve',
    configureServer(server) {
      const logger = server.config.logger
      server.ws.on('lcm:page-view', (pathname: unknown) => {
        if (typeof pathname === 'string' && pathname.startsWith('/')) {
          logger.info(`page_view path=${JSON.stringify(pathname.split(/[?#]/, 1)[0].slice(0, 256))}`)
        }
      })

      server.middlewares.use((req, res, next) => {
        const path = req.url?.split('?', 1)[0]
        if (!path?.startsWith('/api/')) return next()

        const id = randomUUID()
        const start = performance.now()
        req.headers['x-request-id'] = id
        res.once('close', () => {
          const elapsed = (performance.now() - start).toFixed(1)
          const status = res.writableFinished ? res.statusCode : 'aborted'
          logger.info(`api_proxy method=${req.method} path=${JSON.stringify(path)} status=${status} elapsed_ms=${elapsed} request_id=${id}`)
        })
        next()
      })
    },
  }
}
