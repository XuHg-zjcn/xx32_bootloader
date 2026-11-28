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
'''
由于生成文件过大，需要找出占用空间较大的函数并进行优化，由此编写此程序
此程序能解析GCC输出的map文件，能按各函数占用空间大小排序，输出排序后的列表，绘制饼状图
链接时优化(gcc `-flto`选项)会使多个函数合并成一个，难以分析组成比例，可关闭优化后重新编译再分析
'''
import sys
import re
import os
import matplotlib.pyplot as plt


def skip_to_map(f):
    while True:
        line = f.readline()
        if line == 'Linker script and memory map\n':
            break

def get_size_of_relat_bin(path):
    if path[-4:] != '.map':
        return None
    path_bin = path[:-4] + '.bin'
    if not os.path.isfile(path_bin):
        return None
    return os.stat(path_bin).st_size

def read_map(f):
    def put_item(name, addr, size):
        if size == 0: # 忽略大小为0的数据
            return
        # 分析其他工程里的map文件会发生错误，暂时屏蔽
        #if name in d_name:
        #    raise Exception(f'{name} ready in d_name dict')
        if addr in d_addr:
            raise Exception(f'{addr} ready in d_addr dict')
        addr = int(addr, base=16)
        size = int(size, base=16)
        d_name[name] = (addr, size)
        d_addr[addr] = (size, name)
        tps.append((addr, size, name))
        #print(f'{size:4} {name}')

    pattern_name_and_size = r'^ ([\.\w]+)\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)'
    pattern_nameonly = r'^ ([\.\w]+)'
    pattern_sizeonly = r'^\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)'
    sections = ['.text', '.data', '.rodata', '.isr_vector', '.init', '.fini'] # 这些段会计入统计
    d_name = {}  # name为键的字典
    d_addr = {}  # addr为键的字典
    tps = []     # 三元tuple组成的列表

    while True:
        line = f.readline()
        if len(line) == 0:
            # 读完了
            break
        if line[:2] != ' .':
            continue
        line1 = line[1:]
        if not any(map(lambda x:x in line1, sections)):
            # 不是在`sections`中的段，跳过
            continue
        m1 = re.match(pattern_name_and_size, line)
        if m1:
            # 找到同时带名称和地址、大小的行
            name = m1.group(1)
            addr = m1.group(2)
            size = m1.group(3)
            put_item(name, addr, size)
        else:
            # 没有同时找到名称、地址和大小，可能是分成两行表示
            m2 = re.match(pattern_nameonly, line)
            if m2 is None:
                continue
            # 找到名称
            name = m2.group(1)
            line2 = f.readline() # 读取下一行
            m3 = re.match(pattern_sizeonly, line2)
            if m3 is None:
                continue
            # 找到地址和大小
            addr = m3.group(1)
            size = m3.group(2)
            put_item(name, addr, size)
    return d_name, d_addr, tps


if __name__ == '__main__':
    path = sys.argv[1]  # 程序命令行参数为输入文件路径
    f = open(path, 'r')
    skip_to_map(f)
    d_name, d_addr, tps = read_map(f)
    f.close()

    addr_prev_end = None
    sum_skip_bytes = 0
    tps_sortby_addr = sorted(tps, key=lambda x:x[0])
    has_overlap = False
    print('按位置排序')
    print('startaddr|size|name')
    for addr, size, name in tps_sortby_addr:
        if addr_prev_end is not None:
            if addr_prev_end > addr:
                print(f'found overlap:{addr} {size} {name}')
                has_overlap = True
            elif addr_prev_end < addr:
                skip_bytes = addr-addr_prev_end
                if skip_bytes < 1024:
                    sum_skip_bytes += skip_bytes
                    print(f'\033[34m{addr_prev_end:08x} {skip_bytes:5} skip bytes\033[0m')
        addr_prev_end = addr + size
        print(f'{addr:08x} {size:5} {name}')
    if has_overlap:
        print(f'发现有数据重叠，可能是数据提取过程有误')
    print(f'发现{sum_skip_bytes}字节被跳过')

    print('================================')

    print('按大小排序')
    tps.append((0, sum_skip_bytes, 'skip bytes')) # 将跳过的字节加入tps元组列表
    tps_sortby_size = sorted(tps, key=lambda x:x[1])
    sizes = list(map(lambda x:x[1], tps_sortby_size))
    names = list(map(lambda x:x[2], tps_sortby_size))
    sumsize = sum(sizes)
    print('startaddr|size|percen|name')
    for addr, size, name in tps_sortby_size:
        print(f'{addr:08x} {size:5} {size/sumsize:6.1%} {name}')
    print()
    print(f'sumsize={sumsize}, count={len(tps)}')

    print('================================')

    print('对比二进制文件')
    size_bin = get_size_of_relat_bin(path)
    if size_bin is None:
        print('没有找到相关二进制文件')
    elif size_bin == sumsize:
        print('二进制大小与以上的和一致')
    elif size_bin != sumsize:
        print(f'二进制大小{size_bin}, 相差{size_bin-sumsize}字节')

    plt.pie(sizes, labels=names)
    plt.show()
