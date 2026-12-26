cmake_minimum_required(VERSION 3.22)

project(obs_mobile_opt_android_smoke LANGUAGES C)

add_library(obs_mobile_opt_android_smoke SHARED src/smoke.c)

target_compile_features(obs_mobile_opt_android_smoke PRIVATE c_std_11)
target_compile_definitions(obs_mobile_opt_android_smoke PRIVATE
  OBS_MOBILE_OPT_ANDROID_SMOKE=1
)

set_target_properties(obs_mobile_opt_android_smoke PROPERTIES
  OUTPUT_NAME "obs_mobile_opt_android_smoke"
  C_VISIBILITY_PRESET hidden
  VISIBILITY_INLINES_HIDDEN YES
)
