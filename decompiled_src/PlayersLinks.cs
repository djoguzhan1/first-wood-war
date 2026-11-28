using System;
using UnityEngine;

[Serializable]
public class PlayersLinks
{
	public Transform[] mainObject;

	public Transform buildingPanel;

	public Transform manaObject;

	public Transform panelTurrets;

	public Transform panelUpgradesTurrets;

	public Transform panelVillages;

	public Transform resourcesPanel;

	public Transform upgradesPanel;

	public Transform topPanel;

	public Transform resourcesPanelContainer;

	public GameObject resourcesPanelNuts;

	public PlayersLinks()
	{
		mainObject = new Transform[5];
	}
}
