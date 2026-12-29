import { readFileSync } from 'node:fs'
import { resolve, sep } from 'node:path'
import type { UserConfig } from 'vite'

// Only the offline export needs to work when opened directly via file://.
export const portable: UserConfig = process.env.SLIDEV_PORTABLE === '1' ? {
  build: {
    modulePreload: false,
    cssCodeSplit: false,
    assetsInlineLimit: Infinity,
    chunkSizeWarningLimit: 10000,
  },
  plugins: [{
    name: 'portable-single-chunk',
    transform(code, id) {
      // Slidev otherwise preloads the original /figs paths even for embedded images.
      if (id === '/@slidev/configs') {
        const config = JSON.parse(code.replace(/^export default /, ''))
        return `export default ${JSON.stringify({ ...config, preloadImages: false })}`
      }
    },
    outputOptions(options) {
      // Slidev normally splits out Vue, Shiki and other dependencies.
      delete options.manualChunks
      options.codeSplitting = false
      return options
    },
  }],
  experimental: {
    renderBuiltUrl(filename, { type, hostType }) {
      if (type !== 'public' || hostType !== 'js') return
      const root = resolve('public')
      const file = resolve(root, filename)
      const mime = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', svg: 'image/svg+xml', webp: 'image/webp', gif: 'image/gif', avif: 'image/avif' }
      const ext = filename.split('.').pop()?.toLowerCase() as keyof typeof mime
      if (!file.startsWith(root + sep) || !Object.hasOwn(mime, ext))
        throw new Error(`无法内嵌离线资源 ${filename}`)
      return { runtime: JSON.stringify(`data:${mime[ext]};base64,${readFileSync(file).toString('base64')}`) }
    },
  },
} : {}
