from pathlib import Path
import re

# Disable the broken Android Lint analysis tasks only in the WebView plugin.
# This avoids the Java/Kotlin parser crash seen in lintVitalAnalyzeRelease;
# APK compilation and Dart analysis remain enabled.
root_candidates = [Path('android/build.gradle'), Path('android/build.gradle.kts')]
root_gradle = next((p for p in root_candidates if p.exists()), None)
if root_gradle is None:
    raise SystemExit('Android root Gradle file not found')

text = root_gradle.read_text(encoding='utf-8')
marker = '// MAJED_ADSL_CONTROL: disable broken WebView lint tasks'
if marker not in text:
    text += f'''\n\n{marker}
subprojects {{
    plugins.withId("com.android.library") {{
        if (project.name == "webview_flutter_android") {{
            tasks.configureEach {{ task ->
                if (task.name.toLowerCase().contains("lint")) {{
                    task.enabled = false
                }}
            }}
        }}
    }}
}}
'''
root_gradle.write_text(text, encoding='utf-8')

# WebView Flutter supports Android 5.0 (API 21) and newer.
app_candidates = [Path('android/app/build.gradle'), Path('android/app/build.gradle.kts')]
app_gradle = next((p for p in app_candidates if p.exists()), None)
if app_gradle is None:
    raise SystemExit('Android app Gradle file not found')
app = app_gradle.read_text(encoding='utf-8')
app = re.sub(r'minSdk\s*=\s*flutter\.minSdkVersion', 'minSdk = 21', app)
app = re.sub(r'minSdkVersion\s+flutter\.minSdkVersion', 'minSdkVersion 21', app)
app_gradle.write_text(app, encoding='utf-8')
