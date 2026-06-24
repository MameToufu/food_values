import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'path';
import { fileURLToPath } from 'node:url';
import { defineConfig, type Plugin } from 'vite';

const configDir = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(configDir, '../..');
const outputDir = path.resolve(projectRoot, 'outputs/rice-dashboard');
const outputDataDir = path.resolve(outputDir, 'data');

export function isSafeOutputDataPath(baseDir: string, filePath: string): boolean {
  const relativePath = path.relative(baseDir, filePath);
  return relativePath !== '' && !relativePath.startsWith('..') && !path.isAbsolute(relativePath);
}

function serveOutputData(): Plugin {
  return {
    name: 'serve-output-data',
    configureServer(server) {
      server.middlewares.use('/data', (request, response, next) => {
        const requestUrl = new URL(request.url ?? '/', 'http://localhost');
        let relativePath: string;
        try {
          relativePath = decodeURIComponent(requestUrl.pathname).replace(/^\/+/, '');
        } catch {
          next();
          return;
        }
        const filePath = path.resolve(outputDataDir, relativePath);

        if (!isSafeOutputDataPath(outputDataDir, filePath) || !fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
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
