# Source before gzclient. Keep native Linux driver selection intact.
case "${GO1_RENDER:-auto}" in
  software) export LIBGL_ALWAYS_SOFTWARE=1 ;;
  auto)
    unset LIBGL_ALWAYS_SOFTWARE
    if [[ -e /dev/dxg ]] && grep -qi microsoft /proc/sys/kernel/osrelease; then
      adapter="${GO1_GPU:-${MESA_D3D12_DEFAULT_ADAPTER_NAME:-NVIDIA}}"
      if [[ "$adapter" == system ]]; then
        unset MESA_D3D12_DEFAULT_ADAPTER_NAME
      else
        export MESA_D3D12_DEFAULT_ADAPTER_NAME="$adapter"
      fi
    fi ;;
  system) : ;;
  *) echo "GO1_RENDER must be auto, software or system" >&2; return 2 ;;
esac
