# =========================
# Manual Cheat-Sheet Lists
# =========================
group_size = [128, 64, 32, 16, 8, 4, 2, 1]
subnet_mask = [128, 192, 224, 240, 248, 252, 254, 255]
cidr = [25, 26, 27, 28, 29, 30, 31, 32]
octet3 = [17, 18, 19, 20, 21, 22, 23, 24]
octet2 = [9, 10, 11, 12, 13, 14, 15, 16]
octet1 = [1, 2, 3, 4, 5, 6, 7, 8]


# =========================
# Helpers (using your lists)
# =========================
def mask_to_dotted(mask: int) -> str:
    """Return dotted-decimal mask using your subnet_mask cheat-sheet list."""
    if not isinstance(mask, int) or mask < 0 or mask > 32:
        return "Invalid mask"

    full = mask // 8
    rem = mask % 8

    out = ["255"] * full
    if rem != 0:
        out.append(str(subnet_mask[rem - 1]))
    while len(out) < 4:
        out.append("0")
    return ".".join(out)


def dotted_to_mask(mask_str: str) -> int:
    """Convert dotted mask to CIDR (optional utility)."""
    parts = mask_str.strip().split(".")
    if len(parts) != 4:
        raise ValueError("Invalid dotted mask format")
    bits = ""
    for p in parts:
        v = int(p)
        if v < 0 or v > 255:
            raise ValueError("Invalid dotted mask octet")
        bits += f"{v:08b}"
    # Must be contiguous 1s then 0s
    if "01" in bits:
        raise ValueError("Non-contiguous subnet mask")
    return bits.count("1")


def get_block_size(mask: int):
    """Block size in the relevant octet using ONLY your cheat-sheet lists."""
    if mask in cidr:        # 25..32 -> 4th octet
        return group_size[cidr.index(mask)]
    if mask in octet3:      # 17..24 -> 3rd octet
        return group_size[octet3.index(mask)]
    if mask in octet2:      # 9..16  -> 2nd octet
        return group_size[octet2.index(mask)]
    if mask in octet1:      # 1..8   -> 1st octet
        return group_size[octet1.index(mask)]
    if mask == 0:
        return 256
    return None


def get_interesting_octet_index(mask: int):
    """Which octet is 'relevant' for subnet boundaries (manual method)."""
    if mask in cidr:
        return 3
    if mask in octet3:
        return 2
    if mask in octet2:
        return 1
    if mask in octet1 or mask == 0:
        return 0
    return None


def parse_ip(ip: str):
    parts = ip.strip().split(".")
    if len(parts) != 4:
        raise ValueError(f"Invalid IP: {ip}")
    out = []
    for p in parts:
        if not p.isdigit():
            raise ValueError(f"Invalid IP: {ip}")
        v = int(p)
        if v < 0 or v > 255:
            raise ValueError(f"Invalid IP: {ip}")
        out.append(v)
    return out


def ip_list_to_str(a):
    return ".".join(str(x) for x in a)


def ip_to_int(ip: str) -> int:
    o = parse_ip(ip)
    return (o[0] << 24) | (o[1] << 16) | (o[2] << 8) | o[3]


def int_to_ip(n: int) -> str:
    return ".".join(str((n >> s) & 255) for s in (24, 16, 8, 0))


def add_one_ip(ip_list):
    """Add 1 to an IP represented as [a,b,c,d], with carry."""
    a = ip_list[:]
    for i in range(3, -1, -1):
        a[i] += 1
        if a[i] <= 255:
            break
        a[i] = 0
    return a


def sub_one_ip(ip_list):
    """Subtract 1 from an IP represented as [a,b,c,d], with borrow."""
    a = ip_list[:]
    for i in range(3, -1, -1):
        a[i] -= 1
        if a[i] >= 0:
            break
        a[i] = 255
    return a


# ===================================
# SUBNETTING (manual-cheat-sheet way)
# ===================================
def subnetting(ip: str, mask: int):
    """
    Prints:
      Subnet Mask, Network ID, Broadcast ID, First/Last Host, Next Subnet, #Hosts
    Uses your cheat-sheet lists to find block size + relevant octet boundaries.
    """
    ip_oct = parse_ip(ip)

    if not isinstance(mask, int) or mask < 0 or mask > 32:
        print("Invalid mask")
        return

    block = get_block_size(mask)
    idx = get_interesting_octet_index(mask)

    if block is None or idx is None:
        print("Invalid mask")
        return

    # Find the block boundary in the relevant octet
    val = ip_oct[idx]
    net_oct = (val // block) * block
    bcast_oct = net_oct + block - 1

    net = ip_oct[:]
    bcast = ip_oct[:]

    net[idx] = net_oct
    bcast[idx] = bcast_oct

    # Host octets to the right of idx
    for i in range(idx + 1, 4):
        net[i] = 0
        bcast[i] = 255

    Network_ID = ip_list_to_str(net)
    Broadcast_ID = ip_list_to_str(bcast)

    host_bits = 32 - mask

    if mask == 32:
        num_of_hosts = 1
        First_Host = Network_ID
        Last_Host = Network_ID
        Next_Subnet = None
    elif mask == 31:
        # point-to-point: both usable
        num_of_hosts = 2
        First_Host = Network_ID
        Last_Host = Broadcast_ID
        nxt = net[:]
        nxt[idx] = net_oct + block
        for i in range(idx + 1, 4):
            nxt[i] = 0
        Next_Subnet = ip_list_to_str(nxt)
    else:
        num_of_hosts = (2 ** host_bits) - 2
        First_Host = ip_list_to_str(add_one_ip(net))
        Last_Host = ip_list_to_str(sub_one_ip(bcast))

        nxt = net[:]
        nxt[idx] = net_oct + block
        for i in range(idx + 1, 4):
            nxt[i] = 0
        # carry-safe (rarely needed in basic exercises but included)
        for i in range(idx, 0, -1):
            if nxt[i] > 255:
                carry = nxt[i] // 256
                nxt[i] %= 256
                nxt[i - 1] += carry
        Next_Subnet = ip_list_to_str(nxt)

    print("----- SUBNETTING -----")
    print(f"IP Address:     {ip}")
    print(f"CIDR:           /{mask}")
    print(f"Subnet Mask:    {mask_to_dotted(mask)}")
    print(f"Network ID:     {Network_ID}")
    print(f"Broadcast ID:   {Broadcast_ID}")
    print(f"First Host:     {First_Host}")
    print(f"Last Host:      {Last_Host}")
    print(f"Next Subnet:    {Next_Subnet}")
    print(f"Usable Hosts:   {num_of_hosts}")


# ===================================
# SUPERNETTING (smallest cover range)
# ===================================
def parse_entry(entry: str):
    """
    Accepts:
      - "9.9.9.240/29"
      - "9.9.9.128/26"
      - "9.9.46.228"   -> treated as /32
    Returns (ip_str, mask_int)
    """
    e = entry.strip()
    if "/" in e:
        ip, m = e.split("/", 1)
        return ip.strip(), int(m.strip())
    return e, 32


def range_for_entry(entry: str):
    """Get (network_int, broadcast_int) for an entry."""
    ip, m = parse_entry(entry)
    # Use integer-bit mask math for correctness
    ip_int = ip_to_int(ip)
    if m == 0:
        netmask = 0
    else:
        netmask = ((1 << m) - 1) << (32 - m)
    network = ip_int & netmask
    broadcast = network if m == 32 else (network | ((1 << (32 - m)) - 1))
    return network, broadcast


def supernetting(entries):
    """
    entries: list of strings like:
      ["9.9.9.240/29", "9.9.9.128/26", "9.9.46.228"]
    Output: one single supernet that covers them all.
    Also prints 'relevant octet' + 'increment/block' like your manual method.
    """
    if not entries:
        print("No entries given.")
        return

    nets = []
    bcasts = []

    for e in entries:
        n, b = range_for_entry(e)
        nets.append(n)
        bcasts.append(b)

    smallest = min(nets)
    largest = max(bcasts)

    # common prefix between smallest and largest
    diff = smallest ^ largest
    if diff == 0:
        prefix = 32
    else:
        prefix = 32 - diff.bit_length()

    # supernet network + broadcast
    if prefix == 0:
        super_mask_int = 0
    else:
        super_mask_int = ((1 << prefix) - 1) << (32 - prefix)

    super_network = smallest & super_mask_int
    super_broadcast = super_network if prefix == 32 else (super_network | ((1 << (32 - prefix)) - 1))

    # Manual-style "relevant octet" and "increment/block" explanation
    s_ip = [ (smallest >> 24) & 255, (smallest >> 16) & 255, (smallest >> 8) & 255, smallest & 255 ]
    l_ip = [ (largest >> 24) & 255,  (largest >> 16) & 255,  (largest >> 8) & 255,  largest & 255 ]

    relevant_octet = None
    for i in range(4):
        if s_ip[i] != l_ip[i]:
            relevant_octet = i + 1  # 1-based for humans
            break
    if relevant_octet is None:
        relevant_octet = 4  # identical IPs

    # block size in that relevant octet implied by prefix
    # how many bits of the relevant octet are fixed?
    bits_before = (relevant_octet - 1) * 8
    fixed_in_octet = max(0, min(8, prefix - bits_before))
    if fixed_in_octet == 0:
        increment = 256
    else:
        increment = 2 ** (8 - fixed_in_octet)

    print("----- SUPERNETTING -----")
    print("---- Inputs (as ranges) ----")
    for e in entries:
        n, b = range_for_entry(e)
        print(f"{e:18} -> {int_to_ip(n)}  to  {int_to_ip(b)}")

    print("\n---- Extremes ----")
    print(f"Smallest IP (min network):  {int_to_ip(smallest)}")
    print(f"Largest IP (max broadcast): {int_to_ip(largest)}")

    print("\n---- Manual-style hints ----")
    print(f"Relevant Octet:             {relevant_octet}")
    print(f"Increment / Block Size:     {increment}")

    print("\n---- Supernet Result ----")
    print(f"Supernet Network ID:        {int_to_ip(super_network)}")
    print(f"Supernet Broadcast:         {int_to_ip(super_broadcast)}")
    print(f"Supernet CIDR:              {int_to_ip(super_network)}/{prefix}")
    print(f"Supernet Mask:              {mask_to_dotted(prefix)}")


# =========================
# Example usage
# =========================
# Subnetting example:
# subnetting("192.168.10.75", 27)

# Supernetting example:
# supernetting(["9.9.9.240/29", "9.9.9.128/26", "9.9.46.228"])

def run():
    print("\n=== Subnetting & Supernetting Tool ===")
    print("1) Subnetting (single IP + CIDR)")
    print("2) Supernetting (multiple entries, mixed masks)")
    print("0) Exit")

    while True:
        choice = input("\nEnter choice (1/2/0): ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        elif choice == "1":
            ip = input("Enter IP (e.g. 192.168.10.75): ").strip()
            mask_str = input("Enter CIDR mask (e.g. 27): ").strip()

            if not mask_str.isdigit():
                print("Mask must be a number (0-32).")
                continue

            mask = int(mask_str)
            print()
            subnetting(ip, mask)

        elif choice == "2":
            print("\nEnter entries one per line.")
            print("Examples: 9.9.9.240/29   OR   9.9.46.228 (no mask means /32)")
            print("Type 'done' when finished.\n")

            entries = []
            while True:
                line = input("Entry: ").strip()
                if line.lower() == "done":
                    break
                if line:
                    entries.append(line)

            if not entries:
                print("No entries given.")
                continue

            print()
            supernetting(entries)

        else:
            print("Invalid choice. Please enter 1, 2, or 0.")

run()