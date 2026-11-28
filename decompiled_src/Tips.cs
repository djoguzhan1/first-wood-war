using System;

[Serializable]
public class Tips : MonoBehaviourExt
{
	public static TipItem getTip()
	{
		TipItem tipItem = new TipItem();
		LocalizationSystem localizationSystem = TipsConfig.getRandomTip() as LocalizationSystem;
		tipItem.title = localizationSystem.title;
		tipItem.text = localizationSystem.text;
		return tipItem;
	}
}
