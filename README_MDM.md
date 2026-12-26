# YouTube (MDM Patched)

Unofficial maintenance build for the MDM Development Kodi repository. Original
YouTube addon by anxdpanic, bromix and MoojMidge; original notices and licenses
are retained. This is not affiliated with YouTube or Google.

## Baseline and patch

Upstream v7.4.4, commit `922cc0d2b3f2ffbee249d42e69ceaf4d0f34f5c7`.
Version `7.4.4a+mdm.2` retains the two compatibility changes from the working
7.4.4a installation: the Android VR client descriptor and `get_settings()`
accessor in yt_play. The MDM repair disables reuse-port and closes the local
HTTP listening socket before handler/thread cleanup, including the early-return
path. This prevents a stopped local proxy listener remaining open and receiving
requests after the service restarts.

References: [upstream issue 1480](https://github.com/anxdpanic/plugin.video.youtube/issues/1480)
and [proposed fix 1488](https://github.com/anxdpanic/plugin.video.youtube/pull/1488).

Revision 2 skips the playback-history worker only for Flix's valid request marker,
incognito mode and zero seek/clip offsets. Ordinary YouTube playback and
history-enabled requests keep the original monitor and cleanup behavior.

## Installation and updates

Install **YouTube (MDM Patched)** from **MDM Repo (Development)**, under Video
add-ons. It deliberately keeps `plugin.video.youtube`, so existing profile,
sign-in and plugin URLs remain the same. Do not uninstall YouTube or delete its
data first. No user profiles, API keys or credentials are shipped in this build.

This is a maintenance fork, not a separate addon. Kodi can offer a newer upstream
version from another repository. If switching versions manually, select the MDM
Dev entry when retaining this repair. The version suffix does not permanently
pin the addon to MDM or block a newer upstream release. Review and merge future
upstream releases, run the socket regression tests, increment the MDM revision,
then publish an immutable new Dev package. Do not edit already published ZIPs.

## Validation

Run `python -m unittest discover -s tests -v`. Tests extract only the HTTPServer
class from the shipped source; they do not request or play YouTube media.
Original license texts are in `LICENSES/` and source file headers.
