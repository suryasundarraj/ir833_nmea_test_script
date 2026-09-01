import pynmea2


def validate_checksum(sentence):
    """Validate NMEA checksum."""
    try:
        if "*" not in sentence:
            return False

        data, checksum = sentence.rsplit("*", 1)

        # Remove '$'
        data = data.lstrip("$")

        calculated = 0
        for char in data:
            calculated ^= ord(char)

        return calculated == int(checksum, 16)

    except (ValueError, TypeError):
        return False


def parse_gprmc(sentence, device_name="GPS"):

    sentence = sentence.strip()

    print("\n" + "=" * 60)
    print(device_name)
    print("=" * 60)
    print("Raw:", sentence)

    # -----------------------------------------------------
    # Check checksum first
    # -----------------------------------------------------

    checksum_valid = validate_checksum(sentence)

    print("\nChecksum Valid?:", checksum_valid)

    if not checksum_valid:
        print("NMEA Valid?:    False")
        print("Reason:         Invalid checksum")
        return None

    # -----------------------------------------------------
    # Split NMEA fields
    # -----------------------------------------------------

    fields = sentence.split(",")

    if len(fields) < 12:
        print("NMEA Valid?:    False")
        print("Reason:         Incomplete RMC sentence")
        return None

    if fields[0] not in ("$GPRMC", "$GNRMC"):
        print("NMEA Valid?:    False")
        print("Reason:         Not an RMC sentence")
        return None

    # -----------------------------------------------------
    # RMC Status
    #
    # A = Valid
    # V = Invalid
    # -----------------------------------------------------

    rmc_status = fields[2]

    rmc_valid = rmc_status == "A"

    print("RMC Status:     ", rmc_status)
    print("RMC Valid?:     ", rmc_valid)

    # -----------------------------------------------------
    # Parse using pynmea2
    # -----------------------------------------------------

    try:

        msg = pynmea2.parse(sentence, check=False)

        print("\nRMC Data:")
        print("Time:           ", msg.timestamp)
        print("Date:           ", msg.datestamp)
        print("Latitude:       ", msg.latitude)
        print("Longitude:      ", msg.longitude)
        print("Speed:          ", msg.spd_over_grnd, "knots")
        print("Course:         ", msg.true_course, "degrees")

    except Exception as e:

        print("\nPynmea2 parsing error:")
        print(type(e).__name__, "-", str(e))

    # -----------------------------------------------------
    # NMEA 4.1+ fields
    #
    # Field 12 = Mode Indicator
    # Field 13 = Navigation Status
    # -----------------------------------------------------

    if len(fields) > 12:

        mode = fields[12].strip()

        print("Mode:           ", mode)

    if len(fields) > 13:

        nav_status = fields[13].split("*")[0].strip()

        print("Nav Status:     ", nav_status)

    # -----------------------------------------------------
    # Overall result
    # -----------------------------------------------------

    print("\n================ RESULT ================")

    if checksum_valid and rmc_valid:
        print("NMEA Valid?:    TRUE")
    else:
        print("NMEA Valid?:    FALSE")

    return {
        "checksum_valid": checksum_valid,
        "rmc_valid": rmc_valid,
        "status": rmc_status,
    }


# =========================================================
# IR1833
# =========================================================

parse_gprmc(
    "$GPRMC,135518.00,A,4725.133799,N,00921.301803,E,0.0,175.9,200826,0.1,W,A,V*52",
    "IR1833"
)


# =========================================================
# IR829
# =========================================================

parse_gprmc(
    "$GPRMC,043240.0,A,4725.143777,N,00921.293977,E,0.0,0.0,190826,0.1,W,A*1D",
    "IR829"
)
