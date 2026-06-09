import os


def auto_tag_by_filename(filename: str) -> str:
    """
    基于文件名的简单自动打标。
    后续可以替换为大模型 API 自动打标。
    """
    name = filename.lower()
    tags = []

    tag_rules = {
        "character": "角色",
        "hero": "英雄",
        "warrior": "战士",
        "mage": "法师",
        "archer": "弓箭手",
        "robot": "机器人",
        "monster": "怪物",
        "enemy": "敌人",

        "weapon": "武器",
        "sword": "剑",
        "gun": "枪械",
        "axe": "斧头",
        "staff": "法杖",
        "bow": "弓",

        "scene": "场景",
        "forest": "森林",
        "city": "城市",
        "dungeon": "地牢",
        "castle": "城堡",
        "desert": "沙漠",
        "space": "太空",
        "village": "村庄",

        "item": "道具",
        "potion": "药水",
        "coin": "金币",
        "chest": "宝箱",
        "key": "钥匙",

        "effect": "特效",
        "fire": "火焰",
        "ice": "冰系",
        "lightning": "闪电",
        "magic": "魔法",
        "heal": "治疗",

        "red": "红色",
        "blue": "蓝色",
        "green": "绿色",
        "black": "黑色",
        "white": "白色",

        "sci": "科幻",
        "fantasy": "幻想",
        "pixel": "像素风",
        "cartoon": "卡通风",
        "lowpoly": "低多边形"
    }

    for key, value in tag_rules.items():
        if key in name:
            tags.append(value)

    if not tags:
        tags.append("未分类")

    return "，".join(tags)


def infer_asset_type(filename: str) -> str:
    """
    粗略判断素材类型。
    """
    name = filename.lower()

    if any(word in name for word in ["character", "hero", "warrior", "mage", "monster", "enemy"]):
        return "角色"
    if any(word in name for word in ["weapon", "sword", "gun", "axe", "staff", "bow"]):
        return "武器"
    if any(word in name for word in ["scene", "forest", "city", "dungeon", "castle", "desert"]):
        return "场景"
    if any(word in name for word in ["effect", "fire", "ice", "lightning", "magic"]):
        return "特效"
    if any(word in name for word in ["item", "potion", "coin", "chest", "key"]):
        return "道具"

    return "其他"


def generate_usage_suggestion(filename: str) -> str:
    """
    根据文件名和类型生成一个简单用途推荐。
    """
    asset_type = infer_asset_type(filename)

    suggestions = {
        "角色": "可作为游戏角色、NPC 或敌方单位素材使用。",
        "武器": "可作为角色装备、战斗道具或掉落奖励素材使用。",
        "场景": "可作为游戏地图、关卡背景或环境概念素材使用。",
        "特效": "可作为技能释放、攻击反馈或状态效果素材使用。",
        "道具": "可作为背包物品、任务奖励或交互道具素材使用。",
        "其他": "可作为游戏资源库中的候选素材，后续可继续补充人工标签。"
    }

    return suggestions.get(asset_type, suggestions["其他"])