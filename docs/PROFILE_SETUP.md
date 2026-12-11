# GitHub Profile Setup & Optimization Recommendations

Recommendations for **`https://github.com/ShreyashKotian`** based on verified public repositories and deployed products. *(No account settings or other repositories have been modified.)*

---

## 1. Profile Settings

| Field | Recommended Value |
|---|---|
| **Name** | `Shreyash Kotian` |
| **Bio** | `Full Stack & Generative AI Developer \| Building scalable web apps, intelligent AI systems & open-source products.` |
| **Website / Blog** | `https://shreyashkotian.vercel.app` |
| **Location** | `Thane, Maharashtra, India` |
| **Private Contributions** | Optional: Enable *"Include private contributions on my profile"* in GitHub Profile Settings if you want commit activity from private client/product repos reflected authentically in your contribution graph. |

---

## 2. Recommended Pinned Repositories (Up to 6 Public Repos)

Only verified, non-private repositories currently on `@ShreyashKotian` are recommended below:

1. **`EcomGenie`** *(Priority #1 — Flagship)*
   - **Current Status:** Well-documented, active CI (`152` pytest + `23` Vitest passing), `12` topics already configured.
   - **Small Improvement Note:** Its GitHub `Website` field (`homepage`) currently points to `https://shreyashkotian.vercel.app`; consider updating it to `https://ecomgenie.vercel.app`.

2. **`ClaraSite`** *(Priority #2)*
   - **Current Status:** Public TypeScript/HTML/CSS/Python repository with a structured `README.md` and live preview URL (`https://clara-site-alpha.vercel.app`).
   - **Suggested Description:** `ClaraAI interactive SaaS landing page and lead-capture frontend built with TypeScript, Tailwind CSS, and responsive motion UX.`
   - **Suggested Topics:** `typescript`, `tailwindcss`, `landing-page`, `frontend`, `ai-product`

3. **`PortfolioV1`** *(Priority #3 — Portfolio Source)*
   - **Current Status:** Public TypeScript/Vite portfolio repo (`Portfolio Website made with Ai studio`). *(Note: Your newer `portfolio-v2` repo powering `shreyashkotian.vercel.app` is currently private. If you clean/sanitize the fallback key and private contact details out of `portfolio-v2`, publishing `portfolio-v2` and pinning it instead of `PortfolioV1` is strongly recommended.)*
   - **Suggested Description:** `Interactive developer portfolio built with React, TypeScript, and Vite.`
   - **Suggested Topics:** `portfolio`, `react`, `typescript`, `vite`, `frontend`

4. **`ReDemO2`** *(Priority #4)*
   - **Current Status:** Public TypeScript + CSS project with Dockerfile.
   - **Suggested Description:** `Full-stack TypeScript frontend prototype with containerized deployment configuration.`
   - **Suggested Topics:** `typescript`, `react`, `css`, `docker`

5. **`Blog_Site`** *(Priority #5)*
   - **Current Status:** Public Python/Django multi-user blog application.
   - **Suggested Description:** `Django-powered web blog application with authentication, post management, and modular templates.`
   - **Suggested Topics:** `python`, `django`, `web-application`, `backend`

6. **`Shreyash-Portfolio`** *(Priority #6 — Optional until `portfolio-v2` or `BabusFly` is made public)*
   - **Current Status:** Public HTML/CSS/SCSS personal portfolio.
   - **Suggested Description:** `Responsive static developer portfolio crafted with semantic HTML5 and modular SCSS.`
   - **Suggested Topics:** `html5`, `scss`, `portfolio`, `responsive-design`

> **Note on `portfolio-v2` Security Finding (Private):** During verification of `portfolio-v2/api/chat.js`, a hardcoded `FALLBACK_KEY` and personal DOB/phone inside `CV_SYSTEM_INSTRUCTION` were observed. Before ever making `portfolio-v2` public, rotate/remove any fallback credential so it loads strictly from `process.env.GEMINI_API_KEY`.

---

## 3. Publishing Sequence (Once Approved)

```bash
# 1. Create the special public profile repo (only after explicit user approval)
gh repo create ShreyashKotian/ShreyashKotian --public --description "Shreyash Kotian — Full Stack & Generative AI Developer Profile"

# 2. Initialize, commit, and push from the prepared local directory
git init -b main
git add .
git commit -m "feat: create developer profile README, diagrams, live screenshots, and stats workflows"
git remote add origin https://github.com/ShreyashKotian/ShreyashKotian.git
git push -u origin main

# 3. Trigger workflows once to generate the `output` snake branch and verify CI stats
gh workflow run contribution-snake.yml -R ShreyashKotian/ShreyashKotian
gh workflow run update-stats.yml -R ShreyashKotian/ShreyashKotian
```
