import * as esbuild from 'esbuild';
import postcss from 'postcss';
import tailwindcss from 'tailwindcss';
import autoprefixer from 'autoprefixer';
import fs from 'fs';
import path from 'path';

async function buildCSS() {
  const cssPath = path.resolve('src/index.css');
  const css = fs.readFileSync(cssPath, 'utf-8');

  const result = await postcss([tailwindcss, autoprefixer]).process(css, {
    from: cssPath,
  });

  const distDir = 'dist';
  if (!fs.existsSync(distDir)) {
    fs.mkdirSync(distDir, { recursive: true });
  }

  fs.writeFileSync(path.resolve(distDir, 'styles.css'), result.css);
}

async function build(watch = false) {
  await buildCSS();

  const context = await esbuild.context({
    entryPoints: ['src/index.tsx'],
    bundle: true,
    outfile: 'dist/app.js',
    loader: {
      '.tsx': 'jsx',
      '.ts': 'ts',
    },
    format: 'esm',
    jsx: 'automatic',
    jsxImportSource: 'react',
    external: ['react', 'react-dom'],
  });

  if (watch) {
    await context.watch();
    console.log('Watching for changes...');
  } else {
    await context.rebuild();
    await context.dispose();
  }
}

const isWatch = process.argv[2] === '--watch';
build(isWatch).catch(console.error);
