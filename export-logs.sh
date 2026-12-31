#!/system/bin/sh
umask 077
case "$0" in */*) mod_dir=${0%/*} ;; *) mod_dir=. ;; esac
copy_tool="$mod_dir/tbt-log-copy"
. "$mod_dir/log-tools.sh"
[ -x "$copy_tool" ] || chmod 700 "$copy_tool" 2>/dev/null || :
history_dir=/data/hmgapi/logs/phone-projection-tbt-capture
capture_pid=
lane_capture_pid=
lane_history="$history_dir/lane-wire"
mkdir -p "$lane_history" || exit 1
mkdir -p "$history_dir" || exit 1
stage="$history_dir/export.$$"
mkdir -p "$stage" || exit 1
logcat -v threadtime -f "$history_dir/capture.log" -r 2048 -n 5 -s HMG-API:I '*:S' &
capture_pid=$!
start_lane_capture() {
    echo "capture_session runtime=1.0.19 boot=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null) started=$(date)" >> "$lane_history/wire.log"
    logcat -v threadtime -f "$lane_history/wire.log" -r 512 -n 4 -s HMG-TBT-LANE:I '*:S' &
    lane_capture_pid=$!
}
start_lane_capture
cleanup() {
    [ -z "$capture_pid" ] || kill "$capture_pid" 2>/dev/null
    [ -z "$lane_capture_pid" ] || kill "$lane_capture_pid" 2>/dev/null
    [ -z "$reader" ] || kill "$reader" 2>/dev/null
    [ -z "$watchdog" ] || kill "$watchdog" 2>/dev/null
    rm -rf "$stage"
}
trap cleanup EXIT
trap 'exit 0' HUP INT TERM
# Snapshot a fixed number of blocks. Never chase EOF on a file that is still growing.
recent_file() {
    [ -r "$1" ] || return 0
    tbt_recent "$1" 64 || :
}

publish() {
    # Owned helper rejects empty input, uses a unique temporary, fsyncs, then renames.
    if "$copy_tool" "$1" "$2" 2> "$stage/write-error"; then
        return 0
    fi
    # A native helper failing to execute must not stop all diagnostics.
    # Keep its real error on internal storage, and use stock shell tools as recovery.
    fallback_note=/data/hmgapi/logs/phone-projection-tbt-capture/publisher-${HMGAPI_SERVICE:-exporter}.txt
    {
        echo 'runtime=1.0.19'
        echo "boot=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
        echo "captured=$(date)"
        echo 'mode=stock_shell_fallback'
        echo "native_helper=$copy_tool"
        cat "$stage/write-error" 2>/dev/null || :
    } > "$fallback_note"
    fallback_tmp="$2.part.$$"
    if [ -s "$1" ] && (cat "$1" > "$fallback_tmp" && [ -s "$fallback_tmp" ] \
            && cmp "$1" "$fallback_tmp" >/dev/null 2>&1 && sync && mv "$fallback_tmp" "$2" && sync) 2>> "$stage/write-error"; then
        return 0
    fi
    rm -f "$fallback_tmp"
    cat "$stage/write-error" > "$history_dir/export-last-error.txt"
    error=$(cat "$stage/write-error")
    if [ "$error" != "$last_write_error" ]; then
        echo "TBT USB export failed: $error"
        last_write_error="$error"
    fi
    return 1
}
snapshot_state() {
    echo "source=$1"
    if [ ! -e "$1" ]; then echo 'read_status=missing'; return; fi
    if [ ! -r "$1" ]; then echo 'read_status=unreadable'; return; fi
    recent_file "$1" > "$stage/state.raw"
    if [ -s "$stage/state.raw" ]; then
        echo 'read_status=content'
        cat "$stage/state.raw"
    else echo 'read_status=empty_or_read_failed'; fi
}
collect_environment() {
        {
            echo 'runtime=1.0.19'
            echo "captured=$(date)"
            echo "boot=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
            echo '### Mounts (bind views can replace the libraries TBT sees)'
            snapshot_state /proc/mounts
            for state in /data/nemesis/livepatch/table /data/nemesis/livepatch/safe \
                    /data/hmgapi/VERSION /data/nemesis/VERSION; do
                echo "source=$state"
                snapshot_state "$state"
            done
            count=0
            for state in /data/nemesis/livepatch/pkg/*/entries /data/nemesis/livepatch/pkg/*/status; do
                [ -f "$state" ] || continue
                count=$((count+1)); [ "$count" -le 64 ] || break
                echo "source=$state"
                snapshot_state "$state"
            done
            echo 'finished=1'
        } > "$stage/patch-environment.pending"

    publish "$stage/patch-environment.pending" "$history_dir/patch-environment.txt"
}
last_folders=
refresh_ticks=0
while true; do
    kill -0 "$lane_capture_pid" 2>/dev/null || start_lane_capture
    # Collect on internal storage even while the phone occupies the USB port.
    if [ "$refresh_ticks" -eq 0 ] || [ ! -s "$history_dir/patch-environment.txt" ]; then
        collect_environment || :
    fi
    folders=
    for folder in /storage/usb[012]/TBT-LOGS; do
        [ -d "$folder" ] || continue
        tbt_usb_ready "$folder" || continue
        folders="$folders $folder"
    done
    for folder in $folders; do
        case "$folder" in /storage/usb[012]/TBT-LOGS) ;; *) continue ;; esac
        case " $last_folders " in *" $folder "*) [ "$refresh_ticks" -eq 0 ] || continue ;; esac
        {
            echo 'collector_runtime=1.0.19'
            echo "captured=$(date)"
            echo 'phase=collecting_current_logs'
            echo "exporter_pid=$$"
            echo "boot=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
        } > "$stage/status"
        publish "$stage/status" "$folder/export-status.txt" || continue
        recent_file "$history_dir/capture.log" > "$stage/current.raw"
        {
            echo 'capture_method=bounded_file_no_binder_or_logcat_wait'
            if kill -0 "$capture_pid" 2>/dev/null; then echo 'capture_process=running'; else echo 'capture_process=not_running'; fi
        } > "$stage/capture-status"
        # Dedicated rotating capture retains native TLVs even after ordinary logs move on.
        # Copy whole bounded files, including rotations, rather than filtering a recent tail.
        lane_export_failed=0
        for suffix in '' .1 .2 .3 .4; do
            {
                echo 'runtime=1.0.19'
                echo "boot=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
                echo "captured=$(date)"
                echo 'capture_method=dedicated_native_lane_tag_rotating_512KiB_x5'
                if kill -0 "$lane_capture_pid" 2>/dev/null; then
                    echo 'capture_process=running'
                else echo 'capture_process=not_running'; fi
                echo "source=wire.log$suffix"
                if [ -r "$lane_history/wire.log$suffix" ]; then
                    dd if="$lane_history/wire.log$suffix" bs=4096 count=129 2>/dev/null || :
                fi
            } > "$stage/lane-wire.log$suffix"
            publish "$stage/lane-wire.log$suffix" "$folder/lane-wire.log$suffix" || lane_export_failed=1
        done
        # The completed cache also survives a wired CarPlay drive with no USB stick.
        publish "$history_dir/patch-environment.txt" "$folder/patch-environment.txt" || lane_export_failed=1
        : > "$stage/logcat-error.txt"
        {
            echo "build=$(getprop ro.build.product)"
            echo "captured=$(date)"
            echo 'collector_runtime=1.0.19'
            echo "boot_id=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
            echo "uptime=$(cat /proc/uptime 2>/dev/null)"
            cat "$stage/capture-status" "$stage/logcat-error.txt"
            echo '### Installed mod manifest'
            cat /data/hmgapi/mods/wired-carplay-tbt-lx2pe/mod.json 2>/dev/null || :
            echo '### Stock API runtime status'
            echo 'api_status=see_api-result.txt'
            echo '### HMG-API service state'
            recent_file /data/hmgapi/state/services.txt
            echo '### Current logcat snapshot (bounded)'
            recent_file "$stage/current.raw" | grep -E '\[wired-carplay-tbt-lx2pe\]|cluster: .*failed|cluster: no NavigationCluster' || :
            echo '### Recent capture snapshot (fixed-size, current file first)'
            recent_file "$history_dir/capture.log" | grep -F '[wired-carplay-tbt-lx2pe]' || :
            echo '### Recent HMG-API saved snapshot (fixed-size)'
            recent_file /data/hmgapi/logs/hmgapi/log.log | grep -F '[wired-carplay-tbt-lx2pe]' || :
            echo 'finished=1'
        } > "$stage/phone-projection-tbt.log"
        if ! publish "$stage/phone-projection-tbt.log" "$folder/phone-projection-tbt.log"; then
            echo 'phase=primary_write_failed' >> "$stage/status"
            publish "$stage/status" "$folder/export-status.txt"
            continue
        fi
        # The current session is already available even if a later history copy fails.
        {
            cat "$stage/phone-projection-tbt.log"
            echo '### Bounded previous capture files (recent first; historical, not proof of current hooks)'
            for history in "$history_dir"/capture.log.1 "$history_dir"/capture.log.2 \
                    "$history_dir"/capture.log.3 "$history_dir"/capture.log.4 "$history_dir"/capture.log.5 \
                    /data/hmgapi/logs/hmgapi/log.log.1; do
                echo "source=$history"
                recent_file "$history" | grep -F '[wired-carplay-tbt-lx2pe]' || :
            done
            echo 'finished=1'
        } > "$stage/stock-guidance.log"
        {
            echo 'collector=android-auto-1.0.19'
            grep -E 'captured=|Android Auto TBT|Android Auto turn-by-turn|TBT transport app=com.google.android.projection.sink|TBT transport app=com.daudio.app.gpm' "$stage/stock-guidance.log" || :
            echo 'finished=1'
        } > "$stage/android-auto.log"
        {
            echo 'collector=junction-capture-1.0.19'
            grep -E 'captured=|Stock graph probe|Stock navigation API|Phone junction|Junction trial|Junction capture|TBT transport|Cluster trace|guidance source|received route| turn index=|maneuver input' "$stage/stock-guidance.log" || :
            echo 'finished=1'
        } > "$stage/junction-capture.log"
        failed=$lane_export_failed
        for name in stock-guidance.log android-auto.log junction-capture.log; do
            publish "$stage/$name" "$folder/$name" || failed=1
        done
        {
            cat "$stage/status"
            echo "secondary_write_failed=$failed"
            if [ "$failed" -eq 0 ]; then echo 'phase=complete'; else echo 'phase=complete_with_secondary_errors'; fi
            echo 'finished=1'
        } > "$stage/status-final"
        publish "$stage/status-final" "$folder/export-status.txt"
        # Superseded old exporter temporary files are removed only after current log succeeds.
        rm -f "$folder/.phone-projection-tbt.log.part" "$folder/.stock-guidance.log.part" \
            "$folder/.android-auto.log.part" "$folder/.junction-capture.log.part"
        echo "Exported current TBT logs to $folder"
    done
    last_folders="$folders"
    refresh_ticks=$(( (refresh_ticks + 1) % 15 ))
    sleep 2
done
