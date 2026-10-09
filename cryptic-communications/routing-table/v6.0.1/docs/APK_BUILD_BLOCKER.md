# TDOC-CRYPTIC-APK-BUILD-RECOVERY-V6.0.1

**Gate:** blocked / not compiled. **Source branch:** `feature/cryptic-routing-table-v5-5` in the private `machackabook/Project-NexusCryptic` repository.

## Observed GitHub receipt

- Workflow run: `37821281178` (source commit `bc2f5be46f9542d5cea3a11bdd9ccfadfa30f90c`)
- Run `conclusion=startup_failure`; workflow `name=""`; `path=BuildFailed`; job list `[]`.
- No Android SDK, Gradle, Java, or Python CI job executed. This failure cannot establish an Android source compilation problem.
- GitHub Community reports matching synthetic `BuildFailed` pre-job failures affecting other private repositories. That is a comparison, **not proof of this repository's root cause**.

## Next checks (authenticated repository administrator)

1. GitHub repository **Settings → Actions → General**: verify Actions is enabled and the organization's allowed-actions policy permits the workflow's action usages.
2. Check the account or organization **Billing / Actions** budgets and any restrictions.
3. Open the [run](https://github.com/machackabook/Project-NexusCryptic/actions/runs/37821281178). If the pre-job synthetic failure persists after settings checks, ask GitHub Support to inspect workflow dispatcher registration. Include workflow ID `337377647`, blank name, `BuildFailed`, 0 jobs, run ID, timestamp and commit.
4. When GitHub Actions starts a real named workflow, rerun the push/PR workflow. Look for jobs `validate` then `debug-apk`. Artifacts should contain `cryptic-bridge-v6.0.1-debug-apk`.
5. Test the APK on an approved Samsung/ChromeOS Android device; record install receipt and user-confirmed storage permissions as an ADAM gate before promotion.

## Building with Android Studio when Actions is unavailable

On a computer with Android Studio + SDK 35 installed, import `android/` as an Android Gradle project. Use AGP 8.7.3, Gradle 8.9 and JDK 17; invoke `:app:assembleDebug`. Debug APK output will be in `android/app/build/outputs/apk/debug/`. This **cannot** be claimed successful until actually executed.

**Avoid building on the reported Chromebook Android Termux (~592 MiB free).** No scripts in this package enable wireless debugging, privileged execution, WAN listeners, uncontrolled file sharing, or APFS mounting.