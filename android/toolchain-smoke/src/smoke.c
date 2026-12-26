#include <stdint.h>

#if defined(__GNUC__)
#define OBS_MOBILE_OPT_EXPORT __attribute__((visibility("default")))
#else
#define OBS_MOBILE_OPT_EXPORT
#endif

/*
 * Small exported symbol used to verify that the Android NDK toolchain can
 * produce a loadable ARM64 shared library. This is not libobs.
 */
OBS_MOBILE_OPT_EXPORT uint32_t obs_mobile_opt_android_smoke_version(void)
{
    return UINT32_C(1);
}
