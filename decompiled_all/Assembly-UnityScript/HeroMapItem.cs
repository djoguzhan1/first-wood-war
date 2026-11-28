using System;

[Serializable]
public class HeroMapItem
{
	public int mapId;

	public HeroMap.Difficulty difficulty;

	public virtual int getIntDifficulty()
	{
		int result = 0;
		switch (difficulty)
		{
		case HeroMap.Difficulty.Easy:
			result = 0;
			break;
		case HeroMap.Difficulty.Normal:
			result = 1;
			break;
		case HeroMap.Difficulty.Hard:
			result = 2;
			break;
		}
		return result;
	}

	public virtual bool difficultyIs(int dif)
	{
		return (getIntDifficulty() == dif) ? true : false;
	}
}
