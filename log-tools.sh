# Gen5W toolbox helpers: no stat/tail/dirname and no GNU-only options.
tbt_size() {
    size_line=$(ls -ln "$1" 2>/dev/null) || return 1
    set -- $size_line
    file_size=${5:-}
    case "$file_size" in ''|*[!0-9]*) file_size=${4:-} ;; esac
    case "$file_size" in ''|*[!0-9]*) return 1 ;; esac
    echo "$file_size"
}
tbt_recent() {
    recent_size=$(tbt_size "$1") || recent_size=0
    recent_blocks=$(( (recent_size + 4095) / 4096 ))
    recent_first=$((recent_blocks - $2)); [ "$recent_first" -ge 0 ] || recent_first=0
    dd if="$1" bs=4096 skip="$recent_first" count="$2" 2>/dev/null
}
# Diagnose stale FUSE views without remounting or changing storage configuration.
tbt_usb_ready() {
    usb_folder=$1; usb_root=${usb_folder%/*}
    usb_note=/data/hmgapi/logs/phone-projection-tbt-capture/usb-${HMGAPI_SERVICE:-exporter}.txt
    mkdir -p /data/hmgapi/logs/phone-projection-tbt-capture || return 1
    {
        echo 'runtime=1.0.19'
        echo "captured=$(date)"
        echo "path=$usb_folder"
        if [ -r /proc/mounts ]; then
        while IFS=' ' read -r dev point fs rest; do
            if [ "$point" = "$usb_root" ]; then echo "mount=$dev $point $fs $rest"; fi
        done < /proc/mounts
        else echo mount=unavailable; fi
    } > "$usb_note"
    usb_probe="$usb_folder/.tbt-write-probe.$$"
    if (echo tbt > "$usb_probe") 2>> "$usb_note"; then
        rm -f "$usb_probe"
        echo 'write_probe=ok' >> "$usb_note"
        return 0
    fi
    echo 'write_probe=failed' >> "$usb_note"
    return 1
}
