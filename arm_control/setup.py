from setuptools import setup
package_name = 'arm_control'
setup(name=package_name, version='0.0.1', packages=[package_name],
    data_files=[('share/ament_index/resource_index/packages', ['resource/'+package_name]),
                ('share/'+package_name, ['package.xml']),
                ('share/'+package_name+'/launch', ['launch/control.launch.py'])],
                
    install_requires=['setuptools'], zip_safe=True, maintainer='Student',
    maintainer_email='student@example.com', description='Arm GUI and hardware bridge',
    license='Apache-2.0', entry_points={'console_scripts': [
        'arm_gui = arm_control.gui:main', 'hardware_bridge = arm_control.bridge:main']})
