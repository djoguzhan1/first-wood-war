using System;

[Serializable]
public class MapItemBotSkills
{
	public MapItemBotSkill[] easy;

	public MapItemBotSkill[] normal;

	public MapItemBotSkill[] hard;

	public MapItemBotSkill[] nightMare;

	public bool nmDefaultSkills;

	public MapItemBotSkills()
	{
		nmDefaultSkills = true;
	}

	public virtual int getValue(string key, int dif)
	{
		MapItemBotSkill[] array = null;
		if (dif == 3)
		{
			array = nightMare;
		}
		if (dif == 2)
		{
			array = hard;
		}
		if (dif == 1)
		{
			array = normal;
		}
		if (dif == 0)
		{
			array = easy;
		}
		int result;
		if (array == null)
		{
			result = 0;
		}
		else if (array.Length == 0)
		{
			result = 0;
		}
		else
		{
			int num = 0;
			MapItemBotSkill[] array2 = array;
			int length = array2.Length;
			while (true)
			{
				if (num < length)
				{
					if (array2[num].key == key)
					{
						result = array2[num].percent;
						break;
					}
					num++;
					continue;
				}
				result = 0;
				break;
			}
		}
		return result;
	}
}
