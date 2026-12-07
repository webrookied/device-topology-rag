import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'

// ESP32 温湿度实际上报到公网实时监测服务（/api/telemetry 带 sharecode），
// 本地 FastAPI 只提供 /api/graph 与 /api/chat。
// dev 下把 /api/telemetry 单独代理到公网并自动补 sharecode，其余 /api 仍走本地 :8000。
// 凭据从 .env.local 读取（已 gitignore），模板见 .env.local.example。
// 注意：proxy 只在 dev 生效；生产部署需要自己的后端或网关转发。
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const telemetryHost = env.VITE_TELEMETRY_HOST || 'your-service.example.com'
  const sharecode = env.VITE_TELEMETRY_SHARECODE || 'YOUR_SHARECODE_HERE'

  return {
    plugins: [vue()],
    server: {
      port: 5173,
      proxy: {
        '/api/telemetry': {
          target: `https://${telemetryHost}`,
          changeOrigin: true,
          secure: true,
          rewrite: (path) =>
            path.indexOf('sharecode=') !== -1
              ? path
              : path + (path.indexOf('?') !== -1 ? '&' : '?') + `sharecode=${sharecode}`
        },
        '/api': 'http://127.0.0.1:8000'
      }
    }
  }
})
