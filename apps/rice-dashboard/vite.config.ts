import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'path';
import { defineConfig, type Plugin } from 'vite';

const projectRoot = path.resolve(__dirname, '../..');
const outputDir = path.resolve(projectRoot, 'outputs/rice-dashboard');
const outputDataDir = path.resolve(outputDir, 'data');

function serveOutputData(): Plugin {
  return {
    name: 'serve-output-data',
    configureServer(server) {
      server.middlewares.use('/data', (request, response, next) => {
        const requestUrl = new URL(request.url ?? '/', 'http://localhost');
        const relativePath = decodeURIComponent(requestUrl.pathname).replace(/^\/+/, '');
        const filePath = path.resolve(outputDataDir, relativePath);

        if (!filePath.startsWith(outputDataDir) || !fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
          next();
          return;
        }

        response.setHeader('Content-Type', filePath.endsWith('.json') ? 'application/json; charset=utf-8' : 'application/octet-stream');
        fs.createReadStream(filePath).pipe(response);
      });
    },
  };
}

export default defineConfig(() => {
  return {
    plugins: [react(), serveOutputData()],
    publicDir: false as const,
    build: {
      outDir: outputDir,
      emptyOutDir: false,
      rollupOptions: {
        output: {
          assetFileNames: 'assets/[name]-[hash][extname]',
          chunkFileNames: 'assets/[name]-[hash].js',
          entryFileNames: 'assets/[name]-[hash].js',
          manualChunks(id) {
            if (!id.includes('node_modules')) return undefined;
            if (id.includes('recharts') || id.includes('d3-') || id.includes('victory-vendor')) return 'charts';
            return 'vendor';
          },
        },
      },
    },
    resolve: {
      alias: {
        '@': path.resolve(__dirname, 'src'),
      },
    },
    server: {
      fs: {
        allow: [projectRoot],
      },
    },
  };
});
