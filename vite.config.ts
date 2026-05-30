import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function attachStatic(
  middlewares: { use: (p: string, h: (...a: unknown[]) => void) => void },
) {
  attachDir(middlewares, '/figures', path.join(__dirname, 'docs', 'figures'));
  attachDir(middlewares, '/report', path.join(__dirname, 'docs', 'report'), 'text/markdown; charset=utf-8');
}

function attachDir(
  middlewares: { use: (p: string, h: (...a: unknown[]) => void) => void },
  urlPrefix: string,
  dir: string,
  contentType?: string,
) {
  const base = path.resolve(dir);
  middlewares.use(urlPrefix, (req, res, next) => {
    const rel = ((req as { url?: string }).url ?? '/').replace(/^\//, '');
    const filePath = path.join(base, rel);
    if (!filePath.startsWith(base) || !fs.existsSync(filePath)) {
      (next as () => void)();
      return;
    }
    if (contentType) {
      (res as { setHeader: (k: string, v: string) => void }).setHeader('Content-Type', contentType);
    }
    fs.createReadStream(filePath).pipe(res as NodeJS.WritableStream);
  });
}

function staticPlugin(): Plugin {
  return {
    name: 'jingju-static',
    configureServer(server) {
      attachStatic(server.middlewares);
    },
    configurePreviewServer(server) {
      attachStatic(server.middlewares);
    },
  };
}

/** pages/ 为 root 时，将 /src 与 ../src 指到项目 src/ */
function copyDirRecursive(src: string, dest: string) {
  fs.mkdirSync(dest, { recursive: true });
  for (const ent of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, ent.name);
    const d = path.join(dest, ent.name);
    if (ent.isDirectory()) copyDirRecursive(s, d);
    else fs.copyFileSync(s, d);
  }
}

function copyDocsToDistPlugin(): Plugin {
  return {
    name: 'copy-docs-dist',
    closeBundle() {
      const dist = path.resolve(__dirname, 'dist');
      for (const sub of ['figures', 'report'] as const) {
        const src = path.join(__dirname, 'docs', sub);
        const dst = path.join(dist, sub);
        if (fs.existsSync(src)) {
          copyDirRecursive(src, dst);
        }
      }
    },
  };
}

function resolveProjectSrcPlugin(): Plugin {
  const srcDir = path.resolve(__dirname, 'src');
  return {
    name: 'resolve-project-src',
    resolveId(source) {
      if (source.startsWith('/src/')) {
        return path.join(srcDir, source.slice('/src/'.length));
      }
      if (source.startsWith('../src/')) {
        return path.join(srcDir, source.slice('../src/'.length));
      }
      return null;
    },
  };
}

export default defineConfig({
  root: path.resolve(__dirname, 'pages'),
  publicDir: path.resolve(__dirname, 'public'),
  plugins: [react(), staticPlugin(), resolveProjectSrcPlugin(), copyDocsToDistPlugin()],
  build: {
    outDir: path.resolve(__dirname, 'dist'),
    emptyOutDir: true,
    rollupOptions: {
      input: {
        main: path.resolve(__dirname, 'pages/index.html'),
        app: path.resolve(__dirname, 'pages/app.html'),
        creative: path.resolve(__dirname, 'pages/creative.html'),
      },
    },
  },
  resolve: {
    alias: { '@': path.resolve(__dirname, 'src') },
  },
  server: {
    fs: { allow: [__dirname] },
  },
});
