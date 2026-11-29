using System;

[Serializable]
public class ComputerBotPrefs
{
	public ComputerBotStart easy;

	public ComputerBotStart normal;

	public ComputerBotStart hard;

	public ComputerBotStart nightMare;

	public virtual ComputerBotPrefs copyTo()
	{
		ComputerBotPrefs computerBotPrefs = new ComputerBotPrefs();
		computerBotPrefs.easy = new ComputerBotStart(easy);
		computerBotPrefs.normal = new ComputerBotStart(normal);
		computerBotPrefs.hard = new ComputerBotStart(hard);
		computerBotPrefs.nightMare = new ComputerBotStart(nightMare);
		return computerBotPrefs;
	}

	public virtual PlayerResources getEasyResources()
	{
		return easy.resources;
	}

	public virtual PlayerResources getNormalResources()
	{
		return normal.resources;
	}

	public virtual PlayerResources getHardResources()
	{
		return hard.resources;
	}

	public virtual PlayerResources getNightMareResources()
	{
		return nightMare.resources;
	}
}
