#!/system/bin/sh
# Independent of the native publisher and the two normal export services.
umask 077
cache=/data/hmgapi/logs/phone-projection-tbt-recovery
mkdir -p "$cache" || exit 1
case "$0" in */*) mod_dir=${0%/*} ;; *) mod_dir=. ;; esac
. "$mod_dir/log-tools.sh"
while true; do
    {
        echo 'recovery_runtime=1.0.19'
        echo "captured=$(date)"
        echo "boot=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
        echo "uptime=$(cat /proc/uptime 2>/dev/null)"
        for state in /data/hmgapi/mods/wired-carplay-tbt-lx2pe/mod.json \
                /data/hmgapi/run/services.status /data/hmgapi/state/services.txt \
                /data/hmgapi/logs/wired-carplay-tbt-lx2pe/usb-log-export.log \
                /data/hmgapi/logs/wired-carplay-tbt-lx2pe/api-result-export.log \
                /data/hmgapi/logs/phone-projection-tbt-capture/export-last-error.txt \
                /data/hmgapi/logs/phone-projection-tbt-capture/publisher-usb-log-export.txt \
                /data/hmgapi/logs/phone-projection-tbt-capture/publisher-api-result-export.txt \
                /data/hmgapi/logs/phone-projection-tbt-capture/usb-usb-log-export.txt \
                /data/hmgapi/logs/phone-projection-tbt-capture/usb-api-result-export.txt \
                /data/hmgapi/logs/phone-projection-tbt-capture/usb-diagnostic-recovery.txt \
                /data/nemesis/livepatch/table; do
            echo "source=$state"
            if [ -r "$state" ]; then
                tbt_recent "$state" 16 || :
            else echo 'read_status=missing_or_unreadable'; fi
            echo
        done
        echo 'source=/proc/mounts'
        dd if=/proc/mounts bs=4096 count=64 2>/dev/null || :
        echo '### Native publisher executable'
        ls -l /data/hmgapi/mods/wired-carplay-tbt-lx2pe/tbt-log-copy 2>&1 || :
        echo 'finished=1'
    } > "$cache/recovery-status.pending"
    [ ! -s "$cache/recovery-status.pending" ] || mv "$cache/recovery-status.pending" "$cache/recovery-status.txt"
    for folder in /storage/usb[012]/TBT-RECOVERY-LOGS; do
        [ -d "$folder" ] || continue
        tbt_usb_ready "$folder" || continue
        for name in recovery-status.txt carplay-input.log lane-wire.log; do
            case "$name" in
                recovery-status.txt) source="$cache/recovery-status.txt" ;;
                carplay-input.log) source=/data/data/com.daudio.app.dipo/files/hmgapi-carplay-input.log ;;
                lane-wire.log) source=/data/hmgapi/logs/phone-projection-tbt-capture/lane-wire/wire.log ;;
            esac
            [ -r "$source" ] || continue
            target="$folder/$name";temp="$target.part.$$"
            if tbt_recent "$source" 256 > "$temp" && [ -s "$temp" ]; then
                sync && mv "$temp" "$target" && sync || :
            fi
            rm -f "$temp"
        done
    done
    sleep 15
done
