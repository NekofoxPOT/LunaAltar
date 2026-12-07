#
# blake3-文件夹算法测试
#
# 会用到以下字符：
# ( = 40 = 0x28 = b'\x28'
# ) = 41 = 0x29 = b'\x29'
# { = 123 = 0x7B = b'\x7b'
# } = 125 = 0x7D = b'\x7d'
# [ =  91 = 0x5B = b'\x5b'
# ] =  93 = 0x5D = b'\x5d'
# < =  60 = 0x3C = b'\x3c'
# > =  62 = 0x3E = b'\x3e'
# - =  45 = 0x2D = b'\x2d'
# & =  38 = 0x26 = b'\x26'
#
##################################################################################
# 环境准备 #

# 第三方库
import blake3
import os

# 初始化
folder_size = 0

##################################################################################
# 函数积木 #

### b3计算 - 文件 ###
def blake3_file(path: str) -> bytes:

    global folder_size
    print(f"正在计算：{path}")

    # 获取大小
    size = os.path.getsize(path)
    folder_size += size

    # 读取文件
    tmp = blake3.blake3(max_threads=blake3.blake3.AUTO)
    

    # 计算结果
    if size > 0:
        tmp.update_mmap(path)
        file_hash = tmp.digest(length=32)
    else:
        file_hash = b'\x00'

    result = (
        b'\x28' + os.path.basename(path).encode("utf-8") + b'\x2d' + size.to_bytes(8, "little") + b'\x29' +
        b'\x5b' + file_hash + b'\x5d' + b'\x26'
    )

    return result

### 堆栈树序列化 ###
def folder_tree(path: str) -> bytes:
    
    # 初始化环境
    tmp = sorted(os.listdir(path))
    print(f"正在扫描：{path}，共 {len(tmp)} 个项目")
    result = b'\x3c' + os.path.basename(path).encode("utf-8") + b'\x2d' + len(tmp).to_bytes(8, "little") + b'\x3e\x7b'

    # 扫描分类
    for i in tmp:
        # 文件夹
        if os.path.isdir(os.path.join(path, i)):
            result += folder_tree(os.path.join(path, i))
        # 文件
        elif os.path.isfile(os.path.join(path, i)):
            result += blake3_file(os.path.join(path, i))

    # 合并
    result += b'\x7d'
    return result

##################################################################################
# 主程序 #
#########
def main():

    global folder_size

    tmp = rf'C:\Users\13522\Desktop\abc'

    src = os.getcwd()
    os.chdir(tmp)
    folder_size = 0

    result = blake3.blake3(folder_tree('.')).digest(length=32) + folder_size.to_bytes(8, "little")
    print('计算完成：')
    print(result)
    os.chdir(src)

##########################
if __name__ == "__main__":
    main()