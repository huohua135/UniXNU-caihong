/*
 * caihong stage 0: the one platform hook ArmCpu links against.
 * sheng provides it from its prelinked platform-power archive; without the
 * prelink baseline we just supply an empty implementation so the kernel links.
 */
extern "C" void
arm64_platform_sleep_hook(void)
{
}