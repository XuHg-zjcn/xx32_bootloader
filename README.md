#xx32_bootloader
用于STM32及相似芯片的bootloader，用于替代出厂非自由bootloader

## 目标
- 兼容STM32出厂自带bootloader使用的通信协议，AN3155,AN3154,AN3156,AN4221,AN4286等
- 使用多种通信接口下载程序，如UART,RS485,USB,I2C,CAN,SPI等
- 支持多款芯片(计划优先支持STM32,CH32,PY32)
- 身份验证、数字签名和加密功能(计划:主程序和bootloader共用加密库节省Flash空间)
- Flash中储存两个版本主程序，多次失败自动回滚，支持不同容量空间分割，多余空间用于数据存储
- Modbus设备地址，等待时间等参数在Option Bytes中设置(避免程序或bootloader更新时擦除)

## 目前已知问题
这里列出一些设计问题和重大bug

- 不同芯片支持程度失衡(目标是支持多款芯片，但目前只在PY32F003F18U6 MCU上使用)
- 代码复用程度低，有些文件是复制+修改的，不便于统一维护
- `devices/`目录下各芯片支持包目录树结构不统一
- 部分代码注释较少，且风格不统一
- "EntryBootloader"标志检测失败，可能被data/bss段初始化覆盖，需要在SystemInit中检测并记录检测结果

更多小问题可通过`grep -rn TODO`查找

## 版权和许可证
Copyright (C) 2025-2026  Xu Ruijun
本程序使用GNU 通用公共许可证 第三版或更新 授权  
本程序依赖STM32 HAL/LL库（MIT协议）  
