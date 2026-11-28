using System;

[Serializable]
public class MapResources
{
	public bool easySave1Gold;

	public PlayerResources easy;

	public bool normalSave1Gold;

	public PlayerResources normal;

	public bool hardSave1Gold;

	public PlayerResources hard;

	public bool nightMareSave1Gold;

	public PlayerResources nightMare;

	public MapResources(MapResources mResources)
	{
		easySave1Gold = mResources.easySave1Gold;
		normalSave1Gold = mResources.normalSave1Gold;
		hardSave1Gold = mResources.hardSave1Gold;
		nightMareSave1Gold = mResources.nightMareSave1Gold;
		easy = new PlayerResources(mResources.easy);
		normal = new PlayerResources(mResources.normal);
		hard = new PlayerResources(mResources.hard);
		nightMare = new PlayerResources(mResources.nightMare);
	}
}
