using System;

[Serializable]
public class Minimap : MonoBehaviourExt
{
	[NonSerialized]
	public static int towersDepth = 9;

	[NonSerialized]
	public static int roadsDepth;

	[NonSerialized]
	public static int roadsColoredDepth = 1;

	[NonSerialized]
	public static int pointsDepth = 2;

	[NonSerialized]
	public static int pointsIconDepth = 7;

	[NonSerialized]
	public static int pointsProgressDepth = 8;

	[NonSerialized]
	public static int castlesDepth = 6;

	[NonSerialized]
	public static int villagesDepth = 6;

	[NonSerialized]
	public static int unitsDepth = 15;

	[NonSerialized]
	public static int unitsArrowsDepth = 14;

	[NonSerialized]
	public static int switchersDepth = 4;

	[NonSerialized]
	public static int switchersCheckedDepth = 5;

	[NonSerialized]
	public static int buildingPlacesDepth = 10;

	[NonSerialized]
	public static int barDepth = 120;

	[NonSerialized]
	public static int barScaleDepth = 121;
}
