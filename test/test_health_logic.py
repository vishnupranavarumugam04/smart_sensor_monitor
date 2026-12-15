from smart_sensor_monitor.health_logic import determine_motor_status


def test_all_sensors_normal():

    statuses = ['NORMAL', 'NORMAL', 'NORMAL']

    assert determine_motor_status(statuses) == 'NORMAL'


def test_temperature_warning():

    statuses = ['WARNING', 'NORMAL', 'NORMAL']

    assert determine_motor_status(statuses) == 'WARNING'


def test_vibration_critical():

    statuses = ['NORMAL', 'CRITICAL', 'NORMAL']

    assert determine_motor_status(statuses) == 'CRITICAL'


def test_critical_has_priority_over_warning():

    statuses = ['WARNING', 'CRITICAL', 'NORMAL']

    assert determine_motor_status(statuses) == 'CRITICAL'


def test_unknown_sensor_status():

    statuses = ['NORMAL', 'UNKNOWN', 'NORMAL']

    assert determine_motor_status(statuses) == 'UNKNOWN'


def test_empty_sensor_list():

    statuses = []

    assert determine_motor_status(statuses) == 'UNKNOWN'


def test_all_three_sensors_warning():

    statuses = ['WARNING', 'WARNING', 'WARNING']

    assert determine_motor_status(statuses) == 'WARNING'


def test_all_three_sensors_critical():

    statuses = ['CRITICAL', 'CRITICAL', 'CRITICAL']

    assert determine_motor_status(statuses) == 'CRITICAL'


def test_invalid_sensor_status():

    statuses = ['NORMAL', 'FAULT', 'NORMAL']

    assert determine_motor_status(statuses) == 'UNKNOWN'
