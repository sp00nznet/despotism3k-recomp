// Despotism 3k QoL / "slightly less brutal" mod layer. Opt-in at lift time; the faithful build stays default.
// Every tweak has a switch in QoLConfig; qol.ini next to the exe (key=value, '#' comments) overrides any field.
// C# 5 only (built with the .NET Framework csc). Design notes and original values: docs/qol.md.
using System;
using System.Globalization;
using System.IO;
using System.Reflection;
using Newtonsoft.Json.Linq;
using UnityEngine;
using Despotism;

namespace Despotism3kQoL
{
    [AttributeUsage(AttributeTargets.Method)]
    public sealed class ReplaceAttribute : Attribute { public ReplaceAttribute(string target) { } }

    [AttributeUsage(AttributeTargets.Method)]
    public sealed class PostfixAttribute : Attribute { public PostfixAttribute(string target) { } }

    public static class QoLConfig
    {
        // ---- balance (patched into the settings JSON as it is loaded) ----
        public static bool Balance = true;                 // master switch for this block
        public static float PowerLossMult = 0.85f;         // levels[].lossPerPeriod (energy drained per feeding)
        public static float HealthLossTimeMult = 1.20f;    // Pool.timeToLoseHealth[] (secs for a working human to drain)
        public static float HealthRestoreTimeMult = 0.85f; // Pool.timeToRestoreHealth 70 (secs to heal in the pool)
        public static float FoodPeriodMult = 0.85f;        // Producer.period 12 (secs per food pack)
        public static float InitialFoodAdd = 10f;          // Game.InitialFood 40
        public static float UpgradeCostMult = 0.90f;       // <device>.upgradeCost[], Manipulator.upgradeCost[]
        public static bool TouchEndless = false;           // also scale levelsEndless[].lossPerPeriod
        public static bool DisableAchievements = true;     // Balance games count like the Easy collection

        // ---- controls / UI ----
        public static bool MapScrollFix = true;            // MapScrollAction.TryKeyboard 8 px/frame -> px/sec
        public static float MapScrollPxPerSec = 720f;      // original = 480 px/s at 60 fps, 1152 at 144 fps
        public static bool KeyRepeat = true;               // DigitalInputAction repeat thresholds
        public static float KeyFirstRepeat = 0.35f;        // original 0.5 s
        public static float KeyRepeatEvery = 0.10f;        // original 0.2 s
        public static bool TooltipFast = true;
        public static float TooltipDelay = 0.25f;          // Tooltip.wait original 0.5 s
        public static float FastSpeedMult = 2f;            // TimeScaleButton fast toggle; original 2 (kept)

        static bool loaded;

        public static void Load()
        {
            if (loaded) return;
            loaded = true;
            try
            {
                string path = Application.dataPath + "/../qol.ini";
                if (!File.Exists(path)) return;
                foreach (string raw in File.ReadAllLines(path))
                {
                    string line = raw.Trim();
                    if (line.Length == 0 || line[0] == '#' || line[0] == ';' || line[0] == '[') continue;
                    int eq = line.IndexOf('=');
                    if (eq <= 0) continue;
                    FieldInfo f = typeof(QoLConfig).GetField(line.Substring(0, eq).Trim(),
                        BindingFlags.Public | BindingFlags.Static | BindingFlags.IgnoreCase);
                    if (f == null) continue;
                    string v = line.Substring(eq + 1).Trim();
                    if (f.FieldType == typeof(bool))
                        f.SetValue(null, v == "1" || v.Equals("true", StringComparison.OrdinalIgnoreCase)
                                         || v.Equals("on", StringComparison.OrdinalIgnoreCase));
                    else if (f.FieldType == typeof(float))
                        f.SetValue(null, float.Parse(v, CultureInfo.InvariantCulture));
                }
            }
            catch (Exception e) { Debug.LogError("qol.ini: " + e.Message); }
        }
    }

    public static class Hooks
    {
        // ================= balance: settings JSON =================

        // JSONLoader.LoadFile (orig: FileLoader.Load(StreamingAssets, name) ?? "{}"): adds a patch pass over
        // data / collection_* / mode_*, so each collection (mutator set) is softened relative to itself.
        [Replace("Despotism.JSONLoader::LoadFile")]
        public static string LoadFile(JSONLoader self, string fileName)
        {
            string text = FileLoader.Load(FileLoader.Folder.StreamingAssets, fileName) ?? "{}";
            QoLConfig.Load();
            if (!QoLConfig.Balance) return text;
            if (fileName != "data" && !fileName.StartsWith("collection_") && !fileName.StartsWith("mode_")) return text;
            try
            {
                JObject o = JObject.Parse(text);
                PatchSettings(o);
                return o.ToString();
            }
            catch (Exception e)
            {
                Debug.LogError("QoL patch " + fileName + ": " + e.Message);
                return text;
            }
        }

        static void PatchSettings(JObject o)
        {
            ScaleEach(o, "levels", "lossPerPeriod", QoLConfig.PowerLossMult);
            if (QoLConfig.TouchEndless) ScaleEach(o, "levelsEndless", "lossPerPeriod", QoLConfig.PowerLossMult);
            Scale(o.SelectToken("Pool.timeToLoseHealth"), QoLConfig.HealthLossTimeMult);
            Scale(o.SelectToken("Pool.timeToRestoreHealth"), QoLConfig.HealthRestoreTimeMult);
            Scale(o.SelectToken("Producer.period"), QoLConfig.FoodPeriodMult);
            JToken food = o.SelectToken("Game.InitialFood");
            if (food != null && food.Type != JTokenType.Null)
                food.Replace(new JValue(food.Value<double>() + QoLConfig.InitialFoodAdd));
            string[] dev = { "Pool", "Generator", "Reproductor", "Producer", "Reactor", "Manipulator" };
            for (int i = 0; i < dev.Length; i++)
                Scale(o.SelectToken(dev[i] + ".upgradeCost"), QoLConfig.UpgradeCostMult);
        }

        static void ScaleEach(JObject o, string arrayPath, string key, float m)
        {
            JArray a = o.SelectToken(arrayPath) as JArray;
            if (a == null) return;
            foreach (JToken t in a) { JObject e = t as JObject; if (e != null) Scale(e[key], m); }
        }

        // number, or array of numbers; integers stay integers (rounded)
        static void Scale(JToken t, float m)
        {
            if (t == null || m == 1f) return;
            JArray a = t as JArray;
            if (a != null) { for (int i = 0; i < a.Count; i++) Scale(a[i], m); return; }
            if (t.Type == JTokenType.Integer)
                t.Replace(new JValue((long)Math.Round(t.Value<double>() * m)));
            else if (t.Type == JTokenType.Float)
                t.Replace(new JValue(t.Value<double>() * m));
        }

        // Achievement.Disabled (orig: Game.Instance == null || collection == Easy): also true for Balance games.
        [Replace("Despotism.Achievement::Disabled")]
        public static bool Disabled(Achievement self)
        {
            QoLConfig.Load();
            if (Game.Instance == null) return true;
            if (QoLConfig.Balance && QoLConfig.DisableAchievements) return true;
            return Game.Instance.collection == Collections.Easy;
        }

        // ================= controls / UI =================

        // MapScrollAction.TryKeyboard: orig moves the map 8 px per key event (frame-rate dependent).
        [Replace("Despotism.MapScrollAction::TryKeyboard")]
        public static void TryKeyboard(MapScrollAction self)
        {
            QoLConfig.Load();
            float s = 8f;
            if (QoLConfig.MapScrollFix)
                s = QoLConfig.MapScrollPxPerSec * Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            if (Input.GetKey(KeyCode.RightArrow)) MapView.Instance.Move(-s, 0f);
            if (Input.GetKey(KeyCode.LeftArrow)) MapView.Instance.Move(s, 0f);
            if (Input.GetKey(KeyCode.DownArrow)) MapView.Instance.Move(0f, s);
            if (Input.GetKey(KeyCode.UpArrow)) MapView.Instance.Move(0f, -s);
        }

        // InputManager.Awake: held-key repeat (arrows = add/remove humans, U, M ...) orig 0.5 s then every 0.2 s.
        [Postfix("Despotism.InputManager::Awake")]
        public static void InputAwake(InputManager self)
        {
            QoLConfig.Load();
            if (!QoLConfig.KeyRepeat) return;
            foreach (DigitalInputAction a in InputManager.digitalActions.Values)
            {
                a.firstRepeatThreshold = QoLConfig.KeyFirstRepeat;
                a.repeatThreshold = QoLConfig.KeyRepeatEvery;
            }
        }

        // Tooltip.Start: hover delay Tooltip.wait orig 0.5 s.
        [Postfix("Despotism.Tooltip::Start")]
        public static void TooltipStart(Tooltip self)
        {
            QoLConfig.Load();
            if (QoLConfig.TooltipFast) self.wait = QoLConfig.TooltipDelay;
        }

        // Navigation.NavigateOut: hard-resets tooltip.wait to 0.5 s after controller focus leaves; keep ours.
        [Postfix("Despotism.Navigation::NavigateOut")]
        public static void NavigateOut(Navigation self)
        {
            if (QoLConfig.TooltipFast && self.tooltip != null) self.tooltip.wait = QoLConfig.TooltipDelay;
        }

        // TimeScaleButton.OnValueChanged: fast-forward toggle orig multiplies Global.TimeScale by 2 (kept by default).
        [Replace("Despotism.TimeScaleButton::OnValueChanged")]
        public static void OnValueChanged(TimeScaleButton self, bool value)
        {
            QoLConfig.Load();
            float m = QoLConfig.FastSpeedMult > 0f ? QoLConfig.FastSpeedMult : 2f;
            if (value) Global.TimeScale *= m; else Global.TimeScale /= m;
            if (Time.timeScale > 0f) Time.timeScale = Global.TimeScale;
        }
    }
}
