using System;

[Serializable]
public class MapItemBotSkill
{
	public string key;

	public int percent;

	private bool _0024initialized__MapItemBotSkill_0024;

	public MapItemBotSkill()
	{
		if (!_0024initialized__MapItemBotSkill_0024)
		{
			key = string.Empty;
			_0024initialized__MapItemBotSkill_0024 = true;
		}
	}

	public MapItemBotSkill(string key, int percent)
	{
		if (!_0024initialized__MapItemBotSkill_0024)
		{
			this.key = string.Empty;
			_0024initialized__MapItemBotSkill_0024 = true;
		}
		this.key = key;
		this.percent = percent;
	}
}
