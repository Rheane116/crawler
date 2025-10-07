import requests
import json
import os
import pandas as pd
import re
from PIL import Image
import io


def read_first_column_pandas(file_path, sheet_name=0):
    # 读取Excel文件
    df = pd.read_excel(file_path, sheet_name=sheet_name)

    # 获取第一列（列名假设为第一行的值），并跳过表头
    first_column_name = df.columns[0]  # 第一列的列名
    first_column_data = df[first_column_name].dropna().tolist()  # 去除空值并转为列表

    return first_column_data


def filter_universities(uni_list):
    """
    过滤独立学院和分校，返回主校名列表
    :param uni_list: 原始高校列表
    :return: 过滤后的主校名列表（去重）
    """
    filtered = []
    for uni in uni_list:
        # 匹配第一个 "大学"、"学院" 或 "学校"
        match = re.search(r"(.+?)(大学|学院|学校)", uni)
        if match:
            main_name = match.group(1) + match.group(2)  # 主校名 = 前缀 + 关键词
            filtered.append(main_name)

    # 去重并保持原顺序（Python 3.7+ 字典有序）
    return list(dict.fromkeys(filtered))

def read_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)




def get_images_from_baidu(keyword, idx, save_dir="./data_add2/"):
    header = {
        "Host": "image.baidu.com",
        "Cookie": "BAIDUID_BFESS=2B04D723FD287992C1001A94222CEA15:FG=1; __bid_n=195698f19c89776e47d0e1; BDUSS=H55Sm5CcmVuOHllejQtTWI3M3p0Y1BBQVF2YTdJV3ZRamU2aG9GNDVzQ0Q3UVpvSUFBQUFBJCQAAAAAAQAAAAEAAAAH3PUeAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAINg32eDYN9nU; BDUSS_BFESS=H55Sm5CcmVuOHllejQtTWI3M3p0Y1BBQVF2YTdJV3ZRamU2aG9GNDVzQ0Q3UVpvSUFBQUFBJCQAAAAAAQAAAAEAAAAH3PUeAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAINg32eDYN9nU; BIDUPSID=2B04D723FD287992C1001A94222CEA15; PSTM=1746814755; BDRCVFR[Wlrz9nm1Igb]=mk3SLVN4HKm; H_PS_PSSID=61027_62325_62862_62967_63041_63046_63153_63156_63189_63194_63161_63211; BA_HECTOR=8l8500aka185ak2024812g8k0gij4m1k1shp422; ZFY=TpRFV7THxGKlxC4lh8Ei72rij2GowCQ1IcUQmC7feu0:C; PSINO=6; delPer=0; BDORZ=FFFB88E999055A3F8A630C64834BD6D0; H_WISE_SIDS=62325_62862_62967_63194_63161",
        "Referer": "https://image.baidu.com/search/index?tn=baiduimage&ipn=r&ct=201326592&cl=2&lm=&st=-1&fm=index&fr=&hs=0&xthttps=111110&sf=1&fmq=&pv=&ic=0&nc=1&z=&se=&showtab=0&fb=0&width=&height=&face=0&istype=2&ie=utf-8&word=%E5%8D%97%E5%8D%8E%E5%A4%A7%E5%AD%A6%E6%A0%A1%E5%BE%BD",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0"
    }
    header1 = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    }
    url = "https://image.baidu.com/search/acjson?"
    params={
        "word":keyword,
        "ie": "utf-8",
        "fp":"result",
        "fr":"",
        "ala":0,
        "applid":"",
        "pn":0,
        "rn":5,
        "nojc":0,
        "gsm":"1e",
        "newReq":1
    }
    res = requests.get(url=url, headers=header,params=params)
    res.encoding='utf-8'
    html = res.text
    #print("111111111111111111111")

    #print(image_url)
    #save_json('./data.json', res.json())

    try:
        image_urls = re.findall('"objurl":"(.*?)",', html, re.S)
    except Exception as e:
        print(f"第{idx}个学校{keyword[:-2]}爬取错误:{e}")
        failed2 = read_json("failed2_fail4.json")
        save_json("failed2_fail4.json", failed2 + [keyword[:-2]])
        return 0

    tot = int(params["rn"])
    end = 2 * tot - 1
    for i in range(tot + 1):
        try:
            cur = 2*i - 1
            if not image_urls or len(image_urls) < cur:
                raise ValueError(f"第{idx}个学校 {keyword[:-2]} 未找到足够的图片 URL")
            image_url = image_urls[cur-1]
            image_resp = requests.get(image_url, headers=header1, stream=True)
            image_resp.raise_for_status()  # 检查 HTTP 请求是否成功
            content_type = image_resp.headers.get('Content-Type', '').lower()
            # 获取二进制数据
            image_data = image_resp.content
            # 检查是否为 JPG 或 PNG
            if 'image/jpeg' in content_type:
                extension = '.jpg'
                save_path = os.path.join(save_dir, f'{keyword[:-2]}{extension}')
                with open(save_path, 'wb') as fp:
                    fp.write(image_data)
                print(f"图片保存成功（JPG）：{save_path}")
                return 200
            elif 'image/png' in content_type:
                extension = '.png'
                save_path = os.path.join(save_dir, f'{keyword[:-2]}{extension}')
                with open(save_path, 'wb') as fp:
                    fp.write(image_data)
                print(f"图片保存成功（PNG）：{save_path}")
                return 200
            else:
                # 尝试转换为 JPG
                try:
                    print(f"检测到非 JPG/PNG 格式（{content_type}），尝试转换为 JPG...")
                    img = Image.open(io.BytesIO(image_data))
                    # 处理 RGBA（透明背景）情况，转换为 RGB
                    if img.mode in ('RGBA', 'LA'):
                        img = img.convert('RGB')
                    # 保存为 JPG
                    save_path = os.path.join(save_dir, f'{keyword[:-2]}.jpg')
                    img.save(save_path, 'JPEG', quality=95)  # 高质量保存
                    print(f"转换成功并保存为 JPG：{save_path}")
                    return 200
                except ValueError as convert_error:
                    if cur == end:
                        error_msg = f"第{idx}个学校 {keyword[:-2]} 转换失败：{str(convert_error)}"
                        print(error_msg)
                        raise ValueError(error_msg)  # 抛出异常
                    else:
                        continue
        except ValueError as ve:  # 捕获格式转换错误
            print(f"第{idx}个学校 {keyword[:-2]} 下载失败：{str(ve)}")
            failed1 = read_json("failed2_fail4.json")
            save_json("failed2_fail4.json", failed1 + [f"{keyword[:-2]}"])
            return 0
        except Exception as e:  # 捕获格式转换错误
            print(f"第{idx}个学校 {keyword[:-2]} 下载失败：{str(e)}")
            failed1 = read_json("failed2_fail4.json")
            save_json("failed2_fail4.json", failed1 + [f"{keyword[:-2]}"])
            return 0


#school_list = read_json("filtered_schools.json")
school_list = read_json("failed2_fail3.json")
success_num= 0
failure_list = []
start = 48
for i, school in enumerate(school_list[start:]):
    print(f"正在爬第{i+start}个学校，学校名：{school}")
    #time.sleep(5)
    ret_code = get_images_from_baidu(school+ "校徽", start + i)
    if ret_code == 200:
        success_num += 1
        print(f"第{i+start}个学校爬取成功，学校名：{school}")

print(f"学校总数:{len(school_list)}")
print(f"爬取成功的数目:{success_num}")
#failed = read_json("failed.json")
#save_json("failed.json",failed + failure_list)
#save_json("failed.json",failure_list)

