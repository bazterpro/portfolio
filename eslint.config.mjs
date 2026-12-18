import eslint from '@eslint/js';
import globals from 'globals';

export default [
  eslint.configs.recommended,
  { files: ['scripts/*.mjs', 'tests/*.mjs'], languageOptions: { globals: globals.node } },
  { files: ['generated-quality/*.js'], languageOptions: { globals: globals.browser } },
];
