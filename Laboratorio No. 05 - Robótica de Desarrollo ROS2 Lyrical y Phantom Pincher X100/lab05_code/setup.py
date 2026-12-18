from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'lab05_code'

setup(
    name=package_name,
    version='0.2.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), sorted(glob('launch/*.launch.py'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Grupo 5B - LabSIR UNAL',
    maintainer_email='acardenass@unal.edu.co',
    description='Nodos ROS 2 y Estudio Web del Laboratorio 05 para Phantom X Pincher X100.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'web_studio = lab05_code.web_studio:main',
            'individual_movement = lab05_code.web_studio:main',
            'teach_and_repeat = lab05_code.web_studio:main',
            'measure_stl = lab05_code.measure_stl:main',
            'calibration = lab05_code.calibration:main',
            'interpolation = lab05_code.interpolation:main',
            'sinusoidal = lab05_code.sinusoidal:main',
            'fk_dh = lab05_code.fk_dh:main',
            'ik = lab05_code.ik:main',
            'tracing = lab05_code.tracing:main',
            'choreography = lab05_code.choreography:main',
            'choreography_cli = lab05_code.choreography_cli:main',
        ],
    },
)
