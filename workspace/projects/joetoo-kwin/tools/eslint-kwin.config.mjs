// Copyright 2026 Joseph Brendler
// SPDX-License-Identifier: GPL-3.0-or-later
//
// ESLint configuration for the joetoo-kwin resident KWin script.
// Development-time validation only; not a production runtime dependency.
//
// Select explicitly with:
// eslint --config tools/eslint-kwin.config.mjs joetoo-kwin-resident.js

export default [
    {
        name: "joetoo-kwin-resident",
        files: ["joetoo-kwin-resident.js"],

        // KWin supplies these globals through its embedded scripting engine.
        // Do not import browser or Node.js globals into this environment.
        languageOptions: {
            ecmaVersion: "latest",
            sourceType: "script",
            globals: {
                workspace: "readonly",
                callDBus: "readonly",
                registerShortcut: "readonly",
                QTimer: "readonly",
                console: "readonly"
            }
        },

        // Report obsolete or unnecessary inline lint suppressions.
        linterOptions: {
            reportUnusedDisableDirectives: "error"
        },

        rules: {
            // Correctness and potential programming errors.
            "no-undef": "error",
            "no-unreachable": "error",
            "no-dupe-keys": "error",
            "no-dupe-args": "error",
            "no-redeclare": "error",
            "no-global-assign": "error",
            "no-fallthrough": "error",

            // Readability and maintainability.
            // A caught exception may be deliberately unused when its
            // diagnostic is fixed or cleanup is best-effort. Flag any
            // accidental use of this explicitly ignored binding.
            "no-unused-vars": ["warn", {
                caughtErrors: "all",
                caughtErrorsIgnorePattern: "^_unusedError$",
                reportUsedIgnorePattern: true
            }],
            "no-unused-expressions": "warn",
            "no-constant-condition": "warn",
            "no-shadow": "warn",
            "no-empty": "warn",
            "prefer-const": "warn",
            "eqeqeq": "warn",

            // Complexity thresholds are advisory, not authorization
            // to alter verified behavior merely to satisfy the linter.
            "complexity": ["warn", 12],
            "max-statements": ["warn", 50],
            "max-depth": ["warn", 4],
            "max-params": ["warn", 5],
            "max-nested-callbacks": ["warn", 3]
        }
    }
];
