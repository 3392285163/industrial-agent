devices = {
    "电机A":{
        "temperature":85,
        "power":2.2,
        "hours":8
    },
    "电机B":{
        "temperature":65,
        "power":1.5,
        "hours":6
    },
    "电机C":{
        "temperature":92,
         "power":3.0,
         "hours":10
}
}


def query_device(name:str)-> str:
    """根据设备名称查询设备运行数据。"""
   
    device = devices.get(name)
    if device is None:
        return "设备不存在"
    
    return str(device)

def check_temperature(name:str ) -> str:  
    """根据设备名称判断设备温度是否异常。"""
    device = devices.get (name )
    if device is None:
        return "设备不存在"
    temperature = device["temperature"]

    if temperature >80:
        return f"{name}温度为{temperature}℃，温度异常"
    else:
        return f"{name }温度为{temperature}℃，温度正常"

def calculate_energy(name:str)-> str:
    """根据设备名称计算运行期间的耗电量。"""
    device = devices.get(name)
    if device is None:
        return"设备不存在"
    power = device ["power"]
    hours = device["hours"]
    energy = power *hours
    return f"{name }耗电量为{energy:.2f} KWh"

if __name__=="__main__":
    print(query_device("电机A"))
    print(check_temperature("电机A"))
    print(check_temperature("电机B"))
    print(calculate_energy("电机C"))
    print(query_device("电机D"))





