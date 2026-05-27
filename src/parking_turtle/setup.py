from setuptools import find_packages, setup

package_name = 'parking_turtle'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/parking.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Student',
    maintainer_email='student@example.com',
    description='Autonomous turtle parking',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'find_nearest_server = parking_turtle.find_nearest_server:main',
            'park_server = parking_turtle.park_server:main',
            'parking_manager = parking_turtle.parking_manager:main',
        ],
    },
)
