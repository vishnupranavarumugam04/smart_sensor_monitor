
def determine_motor_status(statuses):

    if not statuses or 'UNKNOWN' in statuses:
        return 'UNKNOWN'

    if 'CRITICAL' in statuses:
        return 'CRITICAL'

    if 'WARNING' in statuses:
        return 'WARNING'

    if all(status == 'NORMAL' for status in statuses):
        return 'NORMAL'

    return 'UNKNOWN'
