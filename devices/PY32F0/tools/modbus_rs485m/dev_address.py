########################################################################
# Copyright (C) 2026  Xu Ruijun
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
########################################################################
import pymodbus

# change these to your device address
DEVICE_MBADDR = 0x01

#pymodbus API change at 3.10.0, this is dict used for kwargs
#ref:
# https://pymodbus.readthedocs.io/en/stable/source/changelog.html#version-3-10-0
# Change slave to device_id and slave= to device_id=. (#2600)
if tuple(map(int, pymodbus.__version__.split('.'))) < (3,10,0):
    addr_dict = {"slave": DEVICE_MBADDR}
else:
    addr_dict = {"device_id": DEVICE_MBADDR}
