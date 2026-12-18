from glob import glob
import os

from setuptools import setup

package_name = 'pincher_description'


def _mesh_data_files():
    entries = []
    for root, _, names in os.walk('meshes'):
        if not names:
            continue
        files = [os.path.join(root, name) for name in sorted(names)]
        install_dir = os.path.join('share', package_name, root)
        entries.append((install_dir, files))
    return entries


setup(
    name=package_name,
    version='0.2.0',
    packages=[],
    data_files=(
        [
            ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
            ('share/' + package_name, ['package.xml']),
            (os.path.join('share', package_name, 'urdf'), sorted(glob('urdf/*'))),
            (os.path.join('share', package_name, 'rviz'), sorted(glob('rviz/*'))),
            (os.path.join('share', package_name, 'launch'), sorted(glob('launch/*.launch.py'))),
        ]
        + _mesh_data_files()
    ),
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Grupo 5B - LabSIR UNAL',
    maintainer_email='acardenass@unal.edu.co',
    description='URDF/Xacro, mallas y visualizacion RViz2 del PhantomX Pincher X100 en ROS 2 Lyrical Luth.',
    license='BSD-3-Clause',
    entry_points={'console_scripts': []},
)
