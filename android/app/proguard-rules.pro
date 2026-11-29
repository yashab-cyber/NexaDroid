# Keep NexaDroid serialization & Hilt classes intact
-keepattributes *Annotation*
-keepclassmembers class * {
    @kotlinx.serialization.Serializable <fields>;
}
