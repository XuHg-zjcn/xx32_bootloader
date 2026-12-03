#!/usr/bin/env python3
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
# 使用本程序需要py32_rs485_convert转换模块，进行UART与编码RS485转换
import sys
from pymodbus.client import ModbusSerialClient
import device
from dev_address import DEVICE_MBADDR


if __name__ == '__main__':
    addr = int(sys.argv[1], 0)

    client = ModbusSerialClient('/dev/ttyUSB0',
                                baudrate=250000,
                                bytesize=8,
                                parity='N',
                                timeout=0.2)
    client.connect()
    dev = device.Device(client, device_id=DEVICE_MBADDR)
    code = dev.go(addr)
    if code != 0:
        print(f'跳转失败 {code}')
    else:
        print('跳转成功')
