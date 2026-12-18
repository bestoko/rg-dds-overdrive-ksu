// Replaces /system/bin/surfaceflinger (via Magisk magic mount). Starts the real
// compositor, preloading libddsod.so unless persist.ddsod.mode is 0.
#include <stdlib.h>
#include <unistd.h>
#include <sys/system_properties.h>

#define REAL "/system/bin/surfaceflinger_ddsod_real"
#define LIB "/system/lib64/libddsod.so"

int main(int argc, char **argv) {
    (void)argc;
    char v[PROP_VALUE_MAX] = "";
    int mode = 1;
    if (__system_property_get("persist.ddsod.mode", v) > 0) mode = atoi(v);
    if (mode > 0 && access(LIB, R_OK) == 0) setenv("LD_PRELOAD", LIB, 1);
    execv(REAL, argv);
    return 127;
}
