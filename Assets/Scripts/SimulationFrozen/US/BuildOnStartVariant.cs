using System;

[Serializable]
public class BuildOnStartVariant
{
	public bool easyEnabled;

	public StorageUnit easy;

	public bool normalEnabled;

	public StorageUnit normal;

	public bool hardEnabled;

	public StorageUnit hard;

	public bool nightMareEnabled;

	public StorageUnit nightMare;

	public BuildOnStartVariant()
	{
		easyEnabled = true;
		normalEnabled = true;
		hardEnabled = true;
		nightMareEnabled = true;
	}

	public virtual StorageUnit getVariant()
	{
		return PlayerPrefsExt.GetInt("LevelDifficulty", 0) switch
		{
			3 => nightMareEnabled ? nightMare : null, 
			2 => hardEnabled ? hard : null, 
			1 => normalEnabled ? normal : null, 
			_ => easyEnabled ? easy : null, 
		};
	}
}
