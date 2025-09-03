declare module 'react-calendar-heatmap' {
  import { Component } from 'react';

  interface CalendarHeatmapProps {
    values: Array<{
      date: string;
      count: number;
      [key: string]: any;
    }>;
    startDate?: Date;
    endDate?: Date;
    numDays?: number;
    gutterSize?: number;
    horizontal?: boolean;
    showMonthLabels?: boolean;
    showWeekdayLabels?: boolean;
    showOutOfRangeDays?: boolean;
    tooltipDataAttrs?: (value: any) => { [key: string]: string } | {};
    titleForValue?: (value: any) => string;
    classForValue?: (value: any) => string;
    onClick?: (value: any) => void;
    onMouseOver?: (event: React.MouseEvent, value: any) => void;
    onMouseLeave?: (event: React.MouseEvent, value: any) => void;
    transformDayElement?: (dayElement: React.ReactElement, value: any, index: number) => React.ReactElement;
  }

  export default class CalendarHeatmap extends Component<CalendarHeatmapProps> {}
}