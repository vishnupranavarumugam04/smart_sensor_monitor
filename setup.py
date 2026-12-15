from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'smart_sensor_monitor'

setup(
    name=package_name,
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (
            os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    version='0.1.0',
    maintainer='Vishnu Pranav',
    maintainer_email='vishnupranav.dev@gmail.com',
    description='ROS 2-based Industrial Motor Health Monitoring System',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'temperature_sensor=smart_sensor_monitor.temperature_sensor:main',
            'sensor_monitor=smart_sensor_monitor.sensor_monitor:main',
            'vibration_sensor=smart_sensor_monitor.vibration_sensor:main',
            'current_sensor=smart_sensor_monitor.current_sensor:main',
        ],
    },
)
