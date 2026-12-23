#!/usr/bin/env bash
set -euo pipefail

mode="$1"
iso="$2"
log="$3"

if [[ ! -s "$iso" ]]; then
    echo "ISO file is missing or empty: $iso" >&2
    exit 2
fi

qemu_args=(
    -m 4096
    -smp 2
    -cdrom "$iso"
    -boot order=d
    -display none
    -serial "file:$log"
    -monitor none
    -no-reboot
)

case "$mode" in
    bios)
        qemu_args+=(-machine accel=tcg)
        ;;
    uefi)
        ovmf_code=""
        ovmf_vars=""
        for suffix in _4M ""; do
            code="/usr/share/OVMF/OVMF_CODE${suffix}.fd"
            vars="/usr/share/OVMF/OVMF_VARS${suffix}.fd"
            if [[ -f "$code" && -f "$vars" ]]; then
                ovmf_code="$code"
                ovmf_vars="$vars"
                break
            fi
        done
        if [[ -z "$ovmf_code" || -z "$ovmf_vars" ]]; then
            echo "Could not find a matching OVMF firmware and variables image" >&2
            exit 2
        fi

        cp "$ovmf_vars" "$log.vars"
        qemu_args+=(
            -machine q35,accel=tcg
            -drive "if=pflash,format=raw,readonly=on,file=$ovmf_code"
            -drive "if=pflash,format=raw,file=$log.vars"
        )
        ;;
    *)
        echo "Usage: $0 <bios|uefi> <iso> <serial-log>" >&2
        exit 2
        ;;
esac

qemu-system-x86_64 "${qemu_args[@]}" &
qemu_pid=$!

for attempt in {1..60}; do
    if grep -Eq 'Reached target Graphical Interface|Started .*Simple Desktop Display Manager|Started sddm.service' "$log" 2>/dev/null; then
        kill "$qemu_pid"
        wait "$qemu_pid" || true
        exit 0
    fi
    if ! kill -0 "$qemu_pid" 2>/dev/null; then
        wait "$qemu_pid" || true
        break
    fi
    sleep 5
done

kill "$qemu_pid" 2>/dev/null || true
wait "$qemu_pid" || true
echo "ISO did not reach the graphical login target in $mode mode" >&2
tail -n 80 "$log" || true
exit 1
