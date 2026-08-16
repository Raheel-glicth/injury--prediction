import { globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTypeScript from "eslint-config-next/typescript";

const eslintConfig = [
  ...nextVitals,
  ...nextTypeScript,
  {
    rules: {
      // Flagged false positives: both usages fetch data asynchronously on
      // mount and call setState in an async continuation, not synchronously
      // in the effect body (see hooks/useAuth.ts and app/athletes/page.tsx).
      "react-hooks/set-state-in-effect": "off",
    },
  },
  globalIgnores([".next/**", "out/**", "node_modules/**", "next-env.d.ts"]),
];

export default eslintConfig;
